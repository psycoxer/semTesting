import pytest
import httpx
from main import app, Base, engine


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


# ---------- STUDENT TESTS ----------
@pytest.mark.asyncio
async def test_create_student_success():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        res = await ac.post("/students", json={"id": 1, "name": "Alice"})
        assert res.status_code == 200
        assert res.json()["name"] == "Alice"


@pytest.mark.asyncio
async def test_create_student_duplicate():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        await ac.post("/students", json={"id": 2, "name": "Bob"})
        res = await ac.post("/students", json={"id": 2, "name": "Duplicate"})
        assert res.status_code == 400


@pytest.mark.asyncio
async def test_get_and_update_student_success():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        await ac.post("/students", json={"id": 3, "name": "Charlie"})
        res = await ac.get("/students/3")
        assert res.status_code == 200
        assert res.json()["name"] == "Charlie"

        res = await ac.put("/students/3", json={"id": 3, "name": "Charles"})
        assert res.status_code == 200
        assert res.json()["name"] == "Charles"


@pytest.mark.asyncio
async def test_update_student_not_found():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        res = await ac.put("/students/999", json={"id": 999, "name": "Ghost"})
        assert res.status_code == 404


@pytest.mark.asyncio
async def test_delete_student_and_not_found_cases():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        await ac.post("/students", json={"id": 4, "name": "Diana"})
        res = await ac.delete("/students/4")
        assert res.status_code == 200

        # Try deleting again to hit not found branch
        res = await ac.delete("/students/4")
        assert res.status_code == 404


# ---------- CERTIFICATE TESTS ----------
@pytest.mark.asyncio
async def test_create_certificate_success():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        await ac.post("/students", json={"id": 10, "name": "Eve"})
        res = await ac.post(
            "/certificates",
            json={"id": 100, "student_id": 10, "title": "Python Basics", "issuer": "Coursera"},
        )
        assert res.status_code == 200
        assert res.json()["title"] == "Python Basics"


@pytest.mark.asyncio
async def test_create_certificate_duplicate_and_no_student():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        await ac.post("/students", json={"id": 11, "name": "Frank"})
        await ac.post(
            "/certificates",
            json={"id": 101, "student_id": 11, "title": "Blockchain", "issuer": "Udemy"},
        )

        res = await ac.post(
            "/certificates",
            json={"id": 101, "student_id": 11, "title": "Duplicate", "issuer": "Udemy"},
        )
        assert res.status_code == 400

        res = await ac.post(
            "/certificates",
            json={"id": 102, "student_id": 999, "title": "Ghost", "issuer": "Nowhere"},
        )
        assert res.status_code == 404


@pytest.mark.asyncio
async def test_get_and_update_certificate_success():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        await ac.post("/students", json={"id": 12, "name": "Grace"})
        await ac.post(
            "/certificates",
            json={"id": 120, "student_id": 12, "title": "ML", "issuer": "Stanford"},
        )

        res = await ac.get("/certificates/120")
        assert res.status_code == 200
        assert res.json()["issuer"] == "Stanford"

        res = await ac.put(
            "/certificates/120",
            json={"id": 120, "student_id": 12, "title": "Deep Learning", "issuer": "Stanford"},
        )
        assert res.status_code == 200
        assert res.json()["title"] == "Deep Learning"


@pytest.mark.asyncio
async def test_update_certificate_not_found():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        res = await ac.put(
            "/certificates/999",
            json={"id": 999, "student_id": 1, "title": "Missing", "issuer": "None"},
        )
        assert res.status_code == 404


@pytest.mark.asyncio
async def test_delete_certificate_and_not_found_cases():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        await ac.post("/students", json={"id": 13, "name": "Helen"})
        await ac.post(
            "/certificates",
            json={"id": 130, "student_id": 13, "title": "Data Analysis", "issuer": "IBM"},
        )

        res = await ac.delete("/certificates/130")
        assert res.status_code == 200

        res = await ac.delete("/certificates/130")
        assert res.status_code == 404
