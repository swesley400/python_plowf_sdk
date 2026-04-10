"""
Testes do recurso de MEDs do SDK Plowf.
"""

import responses

from plowf import ListMedsParams, PlowfClient, PlowfConfig, ReplyMedData
from plowf.config import BASE_URL


class TestMedsService:
    """Testes para o servico de MEDs."""

    @responses.activate
    def test_list_meds(self):
        responses.add(
            responses.GET,
            f"{BASE_URL}/meds",
            json={
                "data": [
                    {
                        "uuid": "med-uuid",
                        "pix_in_transaction": {
                            "uuid": "pix-uuid",
                            "initiation": {},
                            "value": "10.00",
                            "movement_type": "IN",
                            "type": "EXTERNAL_TRANSFER",
                            "status": "SETTLED",
                            "end_to_end": None,
                            "settled_at": None,
                            "created_at": "2024-01-01T00:00:00Z",
                            "updated_at": "2024-01-01T00:00:00Z",
                        },
                        "attachments": [],
                        "med_type": "RECEIVED_MED",
                        "dispute_type": "UNDEFINED",
                        "status": "PROCESSING",
                        "details": None,
                        "analysis": None,
                        "resolved": False,
                        "created_at": "2024-01-01T00:00:00Z",
                        "updated_at": "2024-01-01T00:00:00Z",
                    }
                ],
                "meta": {
                    "current_page": 1,
                    "from": 1,
                    "last_page": 1,
                    "per_page": 20,
                    "to": 1,
                    "total": 1,
                },
            },
            status=200,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))
        response = client.meds.list(ListMedsParams(status="PROCESSING"))

        assert len(response.data) == 1
        assert response.data[0].uuid == "med-uuid"
        assert response.meta.total == 1

    @responses.activate
    def test_reply_med(self):
        responses.add(
            responses.POST,
            f"{BASE_URL}/meds/med-uuid/reply",
            json={
                "data": {
                    "uuid": "med-uuid",
                    "pix_in_transaction": {
                        "uuid": "pix-uuid",
                        "initiation": {},
                        "value": "10.00",
                        "movement_type": "IN",
                        "type": "EXTERNAL_TRANSFER",
                        "status": "SETTLED",
                        "end_to_end": None,
                        "settled_at": None,
                        "created_at": "2024-01-01T00:00:00Z",
                        "updated_at": "2024-01-01T00:00:00Z",
                    },
                    "attachments": [],
                    "med_type": "RECEIVED_MED",
                    "dispute_type": "UNDEFINED",
                    "status": "PROCESSING",
                    "details": None,
                    "analysis": "ok",
                    "resolved": False,
                    "created_at": "2024-01-01T00:00:00Z",
                    "updated_at": "2024-01-01T00:00:00Z",
                }
            },
            status=200,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))
        response = client.meds.reply("med-uuid", ReplyMedData(accept=True, analysis="ok"))

        assert response.data.uuid == "med-uuid"
        assert response.data.analysis == "ok"
