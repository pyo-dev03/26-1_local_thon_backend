def collect(client, user_id="demo-1", nfc_id="nfc-shop-1"):
    return client.post("/api/stamps/collect", json={"user_id": user_id, "nfc_id": nfc_id})


def test_first_tag_saves_stamp(client):
    assert collect(client).json() == {
        "success": True, "shop_id": "shop-1", "already_collected": False,
    }
    body = client.get("/api/stamps/demo-1").json()
    assert body["collected_count"] == 1
    assert body["total_count"] == 13


def test_same_totem_twice_keeps_one_stamp(client, db):
    collect(client)
    assert collect(client).json()["already_collected"] is True
    assert len(db.rows["stamps"]) == 1


def test_concurrent_tag_is_treated_as_already_collected(client, db):
    # 조회와 저장 사이에 다른 요청이 먼저 저장한 상황
    db.before_insert = lambda row: db.rows["stamps"].append(dict(row))
    res = collect(client)
    assert res.status_code == 200
    assert res.json()["already_collected"] is True
    assert len(db.rows["stamps"]) == 1


def test_entrance_and_unknown_totems_are_rejected(client):
    for nfc_id in ("nfc-entrance", "nfc-shop-14", "shop-1"):
        assert collect(client, nfc_id=nfc_id).status_code == 400


def test_reset_clears_only_that_demo_user(client):
    collect(client, "demo-1")
    collect(client, "demo-2")
    assert client.delete("/api/stamps/demo-1").json()["deleted_count"] == 1
    assert client.get("/api/stamps/demo-1").json()["collected_count"] == 0
    assert client.get("/api/stamps/demo-2").json()["collected_count"] == 1


def test_real_user_stamps_cannot_be_reset(client):
    collect(client, "user-1")
    assert client.delete("/api/stamps/user-1").status_code == 403
    assert client.get("/api/stamps/user-1").json()["collected_count"] == 1
