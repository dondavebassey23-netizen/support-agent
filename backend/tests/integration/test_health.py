# TestClient lets us call the FastAPI app without starting a server
from fastapi.testclient import TestClient

# import the app object we want to test
from app.main import app

# create a test client wrapped around the app
client = TestClient(app)


# pytest runs any function whose name starts with "test_"
def test_health_returns_ok():
    # send a GET request to the root URL
    response = client.get("/")
    # check the request succeeded
    assert response.status_code == 200
    # check the JSON body is what the health route returns
    assert response.json() == {"status": "ok"}