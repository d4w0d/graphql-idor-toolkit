from graphql_idor.id_fuzzer import _classify_response, generate_id_variants
from graphql_idor.query_builder import CandidateField

CANDIDATE = CandidateField(parent_type="Query", field_name="booking", arg_name="id", arg_type="ID")


def test_generate_id_variants_numeric_sequential():
    variants = generate_id_variants("1042", count=3)
    assert "1041" in variants
    assert "1043" in variants
    assert len(variants) == 6  # 3 below + 3 above


def test_generate_id_variants_uuid_returns_random_uuids():
    seed = "550e8400-e29b-41d4-a716-446655440000"
    variants = generate_id_variants(seed, count=4)
    assert len(variants) == 4
    for v in variants:
        assert v != seed
        assert len(v) == 36  # UUID string length


def test_generate_id_variants_unknown_pattern_returns_empty():
    variants = generate_id_variants("abcxyz", count=3)
    assert variants == []


def test_classify_response_access_granted():
    result = {"data": {"booking": {"id": "1041", "__typename": "Booking"}}}
    finding = _classify_response(CANDIDATE, "1041", result)
    assert finding.status == "access_granted"


def test_classify_response_denied_with_error():
    result = {"errors": [{"message": "not authorized"}]}
    finding = _classify_response(CANDIDATE, "9999", result)
    assert finding.status == "denied"
    assert "not authorized" in finding.detail


def test_classify_response_denied_null_no_error():
    result = {"data": {"booking": None}}
    finding = _classify_response(CANDIDATE, "9999", result)
    assert finding.status == "denied"
