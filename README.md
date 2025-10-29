# BlackBox/ WhiteBox testing

Setup:

```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
cd frontend
npm install
cd ..
```

To run whitebox tests:

```bash
pytest --cov=main --cov-report=term-missing -q
```

To run blackbox tests:

```bash
#start the server
uvicorn main:app --reload

#in another session
cd frontend
node ui_tests.js
```
