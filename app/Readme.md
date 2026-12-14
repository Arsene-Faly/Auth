pip install fastapi "uvicorn[standard]" sqlalchemy
pip install "fastapi[standard]"

pip freeze > requirements.txt

fastapi dev app/main.py

pip install "pwdlib[argon2]" "PyJWT[crypto]" python-multipart

pwdlib : hacher et vérifier les mots de passe.
PyJWT : créer et vérifier les tokens JWT.
python-multipart : recevoir les données de connexion sous forme de formulaire OAuth2.