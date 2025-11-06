from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from app.mysql_db import mysql

app = FastAPI(title="VAA Relax Verification")


@app.get("/verify", response_class=HTMLResponse)
def verify(token: str):
    info = mysql.get_verification_by_token(token)
    if not info:
        raise HTTPException(status_code=404, detail="Token no encontrado")
    if info.get("used_at"):
        return "<h3>Este correo ya fue verificado.</h3>"
    mysql.mark_token_used(token)
    return "<h3>¡Correo verificado! Ya puedes iniciar sesión en la app.</h3>"


def main():
    import uvicorn

    uvicorn.run("app.verify_server:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()

