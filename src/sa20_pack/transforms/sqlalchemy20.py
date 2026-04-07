from __future__ import annotations

import ast
from collections import Counter
from typing import Final

import libcst as cst
from libcst import metadata

from sa20_pack.models import ManualReviewFinding, TransformApplication

SAFE_DECLARATIVE_IMPORTS: Final[set[str]] = {
    "declarative_base",
    "declared_attr",
}
LOADER_FUNCTIONS: Final[set[str]] = {
    "contains_eager",
    "joinedload",
    "lazyload",
    "selectinload",
    "subqueryload",
}
CHAIN_METHODS: Final[set[str]] = {
    "distinct",
    "execution_options",
    "filter",
    "filter_by",
    "group_by",
    "having",
    "join",
    "limit",
    "offset",
    "options",
    "order_by",
    "outerjoin",
    "select_from",
    "where",
}
TRANSFORM_INFO: Final[dict[str, tuple[str, float]]] = {
    "declarative_imports": (
        "Rewrite legacy declarative imports to sqlalchemy.orm",
        0.99,
    ),
    "select_list_syntax": (
        "Rewrite select([..]) list syntax to positional arguments",
        0.97,
    ),
    "query_get": (
        "Rewrite session.query(Model).get(pk) to session.get(Model, pk)",
        0.95,
    ),
    "string_join": (
        "Rewrite simple string relationship join() calls to attribute access",
        0.9,
    ),
    "string_loader_option": (
        "Rewrite simple string loader options to attribute access",
        0.88,
    ),
    "dml_constructor_kwargs": (
        "Rewrite simple DML constructor kwargs to generative methods",
        0.92,
    ),
}


def _dotted_name(expr: cst.BaseExpression | None) -> str | None:
    if expr is None:
        return None
    if isinstance(expr, cst.Name):
        return expr.value
    if isinstance(expr, cst.Attribute):
        prefix = _dotted_name(expr.value)
        if prefix is None:
            return None
        return f"{prefix}.{expr.attr.value}"
    return None


def _func_name(expr: cst.BaseExpression) -> str | None:
    if isinstance(expr, cst.Name):
        return expr.value
    if isinstance(expr, cst.Attribute):
        return expr.attr.value
    return None


def _simple_string_value(expr: cst.BaseExpression) -> str | None:
    if not isinstance(expr, cst.SimpleString):
        return None

    try:
        value = ast.literal_eval(expr.value)
    except (ValueError, SyntaxError):
        return None

    if isinstance(value, str):
        return value
    return None


def _is_simple_entity_expr(expr: cst.BaseExpression) -> bool:
    return isinstance(expr, (cst.Name, cst.Attribute))


def _attribute_access(root: cst.BaseExpression, attr_name: str) -> cst.Attribute:
    return cst.Attribute(value=root.deep_clone(), attr=cst.Name(attr_name))


def _infer_root_entity(call: cst.Call) -> cst.BaseExpression | None:
    func_name = _func_name(call.func)

    if (
        func_name == "query"
        and isinstance(call.func, cst.Attribute)
        and len(call.args) == 1
    ):
        candidate = call.args[0].value
        if _is_simple_entity_expr(candidate):
            return candidate

    if func_name == "select" and call.args:
        candidate = call.args[0].value
        if _is_simple_entity_expr(candidate):
            return candidate

    if isinstance(call.func, cst.Attribute) and isinstance(call.func.value, cst.Call):
        if call.func.attr.value in CHAIN_METHODS:
            return _infer_root_entity(call.func.value)

    return None


def _build_generative_dml_chain(
    updated_node: cst.Call,
) -> tuple[cst.BaseExpression, bool]:
    func_name = _func_name(updated_node.func)
    if func_name not in {"insert", "update", "delete"}:
        return updated_node, False
    if len(updated_node.args) != 0 and updated_node.args[0].keyword is not None:
        return updated_node, False

    if len(updated_node.args) == 0:
        return updated_node, False

    positional_args = [arg for arg in updated_node.args if arg.keyword is None]
    keyword_args = [arg for arg in updated_node.args if arg.keyword is not None]

    if len(positional_args) != 1:
        return updated_node, False

    if func_name == "insert":
        supported = {"values"}
    elif func_name == "update":
        supported = {"whereclause", "values"}
    else:
        supported = {"whereclause"}

    if not keyword_args:
        return updated_node, False
    if any(arg.keyword is None for arg in keyword_args):
        return updated_node, False
    if any(
        arg.keyword.value not in supported
        for arg in keyword_args
        if arg.keyword is not None
    ):
        return updated_node, False

    expression: cst.BaseExpression = cst.Call(
        func=updated_node.func,
        args=[cst.Arg(value=positional_args[0].value.deep_clone())],
    )

    for arg in keyword_args:
        assert arg.keyword is not None
        if arg.keyword.value == "whereclause":
            expression = cst.Call(
                func=cst.Attribute(value=expression, attr=cst.Name("where")),
                args=[cst.Arg(value=arg.value)],
            )
        elif arg.keyword.value == "values":
            expression = cst.Call(
                func=cst.Attribute(value=expression, attr=cst.Name("values")),
                args=[cst.Arg(value=arg.value)],
            )

    return expression, True


class SQLAlchemy20Transformer(cst.CSTTransformer):
    METADATA_DEPENDENCIES = (metadata.ParentNodeProvider,)

    def __init__(self) -> None:
        self._counts: Counter[str] = Counter()

    def _record(self, transform_id: str) -> None:
        self._counts[transform_id] += 1

    def applications(self) -> list[TransformApplication]:
        items: list[TransformApplication] = []
        for transform_id, occurrences in sorted(self._counts.items()):
            description, confidence = TRANSFORM_INFO[transform_id]
            items.append(
                TransformApplication(
                    transform_id=transform_id,
                    description=description,
                    confidence=confidence,
                    occurrences=occurrences,
                )
            )
        return items

    def _infer_root_entity_for_node(
        self, original_node: cst.CSTNode
    ) -> cst.BaseExpression | None:
        parent = self.get_metadata(metadata.ParentNodeProvider, original_node, None)
        while parent is not None:
            if isinstance(parent, cst.Call):
                root = _infer_root_entity(parent)
                if root is not None:
                    return root.deep_clone()
            parent = self.get_metadata(metadata.ParentNodeProvider, parent, None)
        return None

    def leave_ImportFrom(
        self, original_node: cst.ImportFrom, updated_node: cst.ImportFrom
    ) -> cst.ImportFrom:
        module_name = _dotted_name(original_node.module)
        if module_name not in {"sqlalchemy.ext", "sqlalchemy.ext.declarative"}:
            return updated_node
        if isinstance(original_node.names, cst.ImportStar):
            return updated_node

        imported_names = {
            alias.name.value
            for alias in original_node.names
            if isinstance(alias.name, cst.Name)
        }
        if not imported_names:
            return updated_node
        if not imported_names.issubset(SAFE_DECLARATIVE_IMPORTS):
            return updated_node

        self._record("declarative_imports")
        return updated_node.with_changes(
            module=cst.parse_expression("sqlalchemy.orm"),
        )

    def leave_Call(
        self, original_node: cst.Call, updated_node: cst.Call
    ) -> cst.BaseExpression:
        query_get = self._rewrite_query_get(updated_node)
        if query_get is not None:
            self._record("query_get")
            return query_get

        select_list = self._rewrite_select_list(updated_node)
        if select_list is not None:
            self._record("select_list_syntax")
            return select_list

        string_join = self._rewrite_string_join(original_node, updated_node)
        if string_join is not None:
            self._record("string_join")
            return string_join

        loader_option = self._rewrite_loader_option(original_node, updated_node)
        if loader_option is not None:
            self._record("string_loader_option")
            return loader_option

        dml_chain, changed = _build_generative_dml_chain(updated_node)
        if changed:
            self._record("dml_constructor_kwargs")
            return dml_chain

        return updated_node

    def _rewrite_query_get(self, updated_node: cst.Call) -> cst.Call | None:
        if not isinstance(updated_node.func, cst.Attribute):
            return None
        if updated_node.func.attr.value != "get":
            return None

        query_call = updated_node.func.value
        if not isinstance(query_call, cst.Call):
            return None
        if not isinstance(query_call.func, cst.Attribute):
            return None
        if query_call.func.attr.value != "query":
            return None
        if len(query_call.args) != 1 or len(updated_node.args) != 1:
            return None

        session_expr = query_call.func.value.deep_clone()
        model_arg = query_call.args[0]
        pk_arg = updated_node.args[0]

        return cst.Call(
            func=cst.Attribute(value=session_expr, attr=cst.Name("get")),
            args=[
                cst.Arg(value=model_arg.value.deep_clone()),
                cst.Arg(value=pk_arg.value.deep_clone()),
            ],
        )

    def _rewrite_select_list(self, updated_node: cst.Call) -> cst.Call | None:
        if _func_name(updated_node.func) != "select":
            return None
        if len(updated_node.args) != 1:
            return None

        only_arg = updated_node.args[0]
        if only_arg.keyword is not None or not isinstance(only_arg.value, cst.List):
            return None

        new_args: list[cst.Arg] = []
        for element in only_arg.value.elements:
            if not isinstance(element, cst.Element):
                return None
            new_args.append(cst.Arg(value=element.value.deep_clone()))

        return updated_node.with_changes(args=new_args)

    def _rewrite_string_join(
        self, original_node: cst.Call, updated_node: cst.Call
    ) -> cst.Call | None:
        if not isinstance(updated_node.func, cst.Attribute):
            return None
        if updated_node.func.attr.value not in {"join", "outerjoin"}:
            return None
        if len(updated_node.args) != 1:
            return None

        relation_name = _simple_string_value(updated_node.args[0].value)
        if relation_name is None or not relation_name.isidentifier():
            return None

        root_entity = _infer_root_entity(updated_node)
        if root_entity is None:
            root_entity = self._infer_root_entity_for_node(original_node)
        if root_entity is None:
            return None

        return updated_node.with_changes(
            args=[cst.Arg(value=_attribute_access(root_entity, relation_name))]
        )

    def _rewrite_loader_option(
        self, original_node: cst.Call, updated_node: cst.Call
    ) -> cst.Call | None:
        if _func_name(updated_node.func) not in LOADER_FUNCTIONS:
            return None
        if len(updated_node.args) != 1:
            return None

        relation_name = _simple_string_value(updated_node.args[0].value)
        if relation_name is None or not relation_name.isidentifier():
            return None

        root_entity = self._infer_root_entity_for_node(original_node)
        if root_entity is None:
            return None

        return updated_node.with_changes(
            args=[cst.Arg(value=_attribute_access(root_entity, relation_name))]
        )


class UnsupportedPatternVisitor(cst.CSTVisitor):
    METADATA_DEPENDENCIES = (metadata.PositionProvider,)

    def __init__(self) -> None:
        self.findings: list[ManualReviewFinding] = []

    def _line(self, node: cst.CSTNode) -> int | None:
        position = self.get_metadata(metadata.PositionProvider, node, None)
        if position is None:
            return None
        return position.start.line

    def _add(
        self, code: str, message: str, node: cst.CSTNode, confidence: float = 1.0
    ) -> None:
        self.findings.append(
            ManualReviewFinding(
                code=code,
                message=message,
                line=self._line(node),
                confidence=confidence,
            )
        )

    def visit_ImportFrom(self, node: cst.ImportFrom) -> None:
        module_name = _dotted_name(node.module)
        if module_name != "sqlalchemy.ext.declarative":
            return

        if isinstance(node.names, cst.ImportStar):
            self._add(
                "declarative_import_star",
                "Import star from sqlalchemy.ext.declarative needs manual review.",
                node,
            )
            return

        imported_names = {
            alias.name.value for alias in node.names if isinstance(alias.name, cst.Name)
        }
        if imported_names and not imported_names.issubset(SAFE_DECLARATIVE_IMPORTS):
            self._add(
                "declarative_mixed_imports",
                "Mixed sqlalchemy.ext.declarative imports were left unchanged "
                "for safety.",
                node,
            )

    def visit_Call(self, node: cst.Call) -> None:
        func_name = _func_name(node.func)

        if isinstance(node.func, cst.Attribute) and node.func.attr.value == "execute":
            receiver_name = _dotted_name(node.func.value)
            if receiver_name is not None and receiver_name.endswith("engine"):
                self._add(
                    "engine_execute_removed",
                    "engine.execute(...) needs a transaction-aware manual rewrite.",
                    node,
                )

        if isinstance(node.func, cst.Attribute) and node.func.attr.value in {
            "join",
            "outerjoin",
        }:
            string_args = [
                value
                for arg in node.args
                for value in [_simple_string_value(arg.value)]
                if value is not None
            ]
            if len(string_args) > 1:
                self._add(
                    "multi_hop_string_join",
                    "Multi-hop string join paths need manual review.",
                    node,
                )
            elif string_args and not string_args[0].isidentifier():
                self._add(
                    "dotted_string_join",
                    "Nested string join paths need manual review.",
                    node,
                )

        if func_name in LOADER_FUNCTIONS and node.args:
            relation_name = _simple_string_value(node.args[0].value)
            if relation_name is not None:
                if "." in relation_name or not relation_name.isidentifier():
                    self._add(
                        "dotted_loader_path",
                        "Nested loader string paths need manual review.",
                        node,
                    )
                else:
                    self._add(
                        "unresolved_loader_path",
                        "Loader option string could not be resolved safely.",
                        node,
                        confidence=0.8,
                    )

        if isinstance(node.func, cst.Attribute) and node.func.attr.value == "from_self":
            self._add(
                "query_from_self_removed",
                "Query.from_self() is outside the current automated coverage.",
                node,
            )

        if func_name in {"insert", "update", "delete"}:
            unsupported_keywords = [
                arg.keyword.value
                for arg in node.args
                if arg.keyword is not None
                and arg.keyword.value not in {"values", "whereclause"}
            ]
            if unsupported_keywords:
                self._add(
                    "unsupported_dml_keywords",
                    "Unsupported DML constructor keywords need manual review.",
                    node,
                )


def apply_sqlalchemy20_transforms(
    source: str,
) -> tuple[str, list[TransformApplication], list[ManualReviewFinding], str | None]:
    try:
        module = cst.parse_module(source)
    except cst.ParserSyntaxError as exc:
        finding = ManualReviewFinding(
            code="parse_error",
            message="File could not be parsed safely by the migration engine.",
            line=exc.raw_line,
        )
        return source, [], [finding], str(exc)

    wrapper = metadata.MetadataWrapper(module)
    transformer = SQLAlchemy20Transformer()
    transformed_module = wrapper.visit(transformer)
    transformed_source = transformed_module.code

    transformed_wrapper = metadata.MetadataWrapper(transformed_module)
    visitor = UnsupportedPatternVisitor()
    transformed_wrapper.visit(visitor)

    return transformed_source, transformer.applications(), visitor.findings, None
