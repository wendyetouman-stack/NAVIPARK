import os

# En local : les variables viennent du fichier .env (jamais sur GitHub).
# Sur Vercel : elles viennent de Settings > Environment Variables.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

DATABASE_URL = os.environ["DATABASE_URL"]
SECRET_KEY = os.environ["SECRET_KEY"]
