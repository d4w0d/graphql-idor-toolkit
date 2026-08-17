from graphql_idor.query_builder import (
    CandidateField,
    build_poc_query,
    find_candidate_fields,
)

SAMPLE_SCHEMA = {
    "types": [
        {
            "name": "Query",
            "fields": [
                {
                    "name": "booking",
                    "args": [{"name": "id", "type": {"name": "ID", "kind": "SCALAR"}}],
                },
                {
                    "name": "search",
                    "args": [{"name": "term", "type": {"name": "String", "kind": "SCALAR"}}],
                },
            ],
        },
        {
            "name": "__SomeIntrospectionType",
            "fields": [],
        },
    ]
}


def test_find_candidate_fields_detects_id_argument():
    candidates = find_candidate_fields(SAMPLE_SCHEMA)
    assert len(candidates) == 1
    assert candidates[0].field_name == "booking"
    assert candidates[0].arg_name == "id"


def test_find_candidate_fields_ignores_non_reference_args():
    candidates = find_candidate_fields(SAMPLE_SCHEMA)
    field_names = [c.field_name for c in candidates]
    assert "search" not in field_names


def test_find_candidate_fields_skips_introspection_meta_types():
    candidates = find_candidate_fields(SAMPLE_SCHEMA)
    assert all(not c.parent_type.startswith("__") for c in candidates)


def test_build_poc_query_includes_variable_and_leaf_fields():
    candidate = CandidateField(
        parent_type="Query", field_name="booking", arg_name="id", arg_type="ID"
    )
    poc = build_poc_query(candidate, "1042")

    assert "booking(id: $val)" in poc.query
    assert poc.variables == {"val": "1042"}
    assert "id" in poc.query
    assert "__typename" in poc.query
