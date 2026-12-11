#!/usr/bin/env python3
"""Envia um arquivo para a URL de upload que o `media_upload` da Higgsfield devolveu.

Uso: python3 subir_higgsfield.py <arquivo> '<upload_url>' [content-type]

O cabeçalho `If-None-Match: *` é obrigatório (vai assinado na URL); sem ele o envio falha.
Quando imprimir HTTP 200, chame `media_confirm` com o media_id.
Usa o curl se existir (respeita proxy e certificados do sistema); senão, o urllib do Python.
"""
import mimetypes
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request


def put_curl(arq, url, ct):
    r = subprocess.run(["curl", "-sS", "-o", "/dev/null" if sys.platform != "win32" else "NUL", "-w", "%{http_code}",
                        "-X", "PUT", "-H", f"Content-Type: {ct}", "-H", "If-None-Match: *",
                        "--data-binary", f"@{arq}", url], capture_output=True, text=True)
    return int(r.stdout.strip() or 0), r.stderr.strip()


def put_urllib(arq, url, ct):
    with open(arq, "rb") as fh:
        dados = fh.read()
    req = urllib.request.Request(url, data=dados, method="PUT",
                                 headers={"Content-Type": ct, "If-None-Match": "*"})
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            return resp.status, ""
    except urllib.error.HTTPError as e:
        return e.code, str(e)
    except urllib.error.URLError as e:
        return 0, str(e)


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    arq, url = sys.argv[1], sys.argv[2]
    ct = sys.argv[3] if len(sys.argv) == 4 else (mimetypes.guess_type(arq)[0] or "application/octet-stream")
    enviar = put_curl if shutil.which("curl") else put_urllib
    for i in range(1, 5):
        code, erro = enviar(arq, url, ct)
        print(f"tentativa {i}: HTTP {code}")
        if code == 200:
            return
        if code == 412:
            sys.exit("412: esse media_id já recebeu um arquivo. Peça outro media_upload.")
        if erro:
            print(erro)
        time.sleep(3 * i)
    sys.exit("falhou. Se aparecer 403 de proxy, a rede do seu ambiente está bloqueando upload.higgsfield.ai: libere esse host.")


if __name__ == "__main__":
    main()
