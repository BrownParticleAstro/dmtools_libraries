"""
Live tests of the DMTools external API through APIClient (issue #2, written
by William Augustyn on the WA_test_implementation branch, ported here).

Skipped by default; see the "Live DMTools API tests" notes in conftest.py.
The write tests create their own records and always try to clean them up.
"""
import pytest

pytestmark = pytest.mark.live


def test_data_schema(anonymous_client):
    # /schema needs no login.
    result = anonymous_client.schema(node_type="Data")

    assert isinstance(result, dict), "Expected a JSON object from /schema"
    assert isinstance(result.get("default_node"), dict), (
        "Expected /schema to return a default_node object for Data"
    )
    assert isinstance(result.get("schema", {}).get("properties"), dict), (
        "Expected /schema to return the Data JSON schema"
    )


def test_unknown_node_type_is_an_error_value(anonymous_client):
    # Client methods return errors instead of raising.
    result = anonymous_client.schema(node_type="NoSuchType")
    assert result.get("success") is False
    assert result.get("status_code") == 404


def test_read_data(client, test_record_id):
    records = client.read(id=test_record_id)

    assert isinstance(records, list), "Expected Client.read() to return a list"
    assert records, f"No record returned for ID {test_record_id}"
    assert isinstance(records[0].get("properties"), dict), (
        f"Expected a properties object for record {test_record_id}"
    )


def test_create_update_delete(writable_client, data):
    client = writable_client
    result = client.create(data)

    assert isinstance(result, dict), "Expected Client.create() to return a dict"
    assert result["status_code"] == 201, "Data creation failed"
    assert isinstance(result.get("message"), list) and result["message"], (
        "Expected Client.create()['message'] to be a nonempty list"
    )
    assert result["message"][0]["success"] is True, "Data creation failed"
    record_id = result["message"][0]["id"]
    deleted = False
    try:
        assert isinstance(result["message"][0]["properties"], dict), (
            "Expected Client.create()['message'][0]['properties'] to be a dict"
        )
        assert result["message"][0]["properties"] == data, "Returned data does not match uploaded data"

        updated_payload = {**data, "label": data["label"] + " (updated)"}
        result = client.update(id=record_id, updated_data=updated_payload)
        assert isinstance(result, dict), "Expected Client.update() to return a dict"
        assert result["status_code"] == 200, "Data update failed"
        assert isinstance(result.get("message"), list) and result["message"], (
            "Expected Client.update()['message'] to be a nonempty list"
        )
        assert result["message"][0]["success"] is True, "Data update failed"
        assert isinstance(result["message"][0]["properties"], dict), (
            "Expected Client.update()['message'][0]['properties'] to be a dict"
        )
        assert result["message"][0]["record"]["id"] == record_id, "Updated id does not match expected id"
        assert result["message"][0]["properties"] == updated_payload, "Returned data does not match updated data"

        records = client.read(id=record_id)
        assert isinstance(records, list) and records, "Updated record was not returned"
        assert records[0]["properties"]["label"] == updated_payload["label"], (
            "Retrieved label does not match updated label"
        )

        result = client.delete(id=record_id)
        assert isinstance(result, dict), "Expected Client.delete() to return a dict"
        assert result["status_code"] == 200, "Data deletion failed"
        assert isinstance(result.get("message"), list) and result["message"], (
            "Expected Client.delete()['message'] to be a nonempty list"
        )
        assert result["message"][0]["success"] is True, "Data deletion failed"
        assert isinstance(result["message"][0]["properties"], dict), (
            "Expected Client.delete()['message'][0]['properties'] to be a dict"
        )
        assert result["message"][0]["record"]["id"] == record_id, "Deleted id does not match expected id"
        deleted = True
        assert result["message"][0]["properties"] == updated_payload, "Deleted data does not match requested data"
        assert client.read(id=record_id)[0]["message"] == "Node not found or access denied", (
            "Node still exists, deletion failed"
        )
    finally:
        if not deleted:
            client.delete(id=record_id)


def test_archive_restore(writable_client, data):
    client = writable_client
    # Make sure the upload works (the full check is in test_create_update_delete).
    result = client.create(data)
    assert isinstance(result, dict), "Expected Client.create() to return a dict"
    assert result["status_code"] == 201, "Data creation failed"
    record_id = result["message"][0]["id"]

    try:
        try:
            archived = client.archive(id=record_id)
            assert archived, "Archive returned an empty list"
            assert isinstance(archived, list), "Expected client.archive() to return a list"
            assert archived[0]["success"] is True, "Archive failed"
            assert archived[0]["properties"] == data, (
                f"Archived data does not match expected data. Received: {archived[0]['properties']}"
            )
            assert archived[0]["message"] == "Node archived", (
                f"Expected message 'Node archived', got: {archived[0]['message']}"
            )
        finally:
            restored = client.archive_reverse(id=record_id)

        assert restored, "Archive reverse returned an empty list"
        assert isinstance(restored, list), (
            f"Expected client.archive_reverse() to return a list, got {type(restored)}"
        )
        assert restored[0]["id"] == record_id, (
            f"Archive reverse id does not match: expected {record_id}, got {restored[0]['id']}"
        )
        assert restored[0]["properties"] == data, (
            f"Restored data does not match expected data. Received: {restored[0]['properties']}"
        )
        assert restored[0]["message"] == "Node archive reversed", (
            f"Expected message 'Node archive reversed', got: {restored[0]['message']}"
        )
    finally:
        client.delete(id=record_id)
