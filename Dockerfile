FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    RESUMEMATCH_MODE=lightweight

WORKDIR /app

COPY requirements.txt .

# Select the verified runtime pins. pip resolves their dependencies using
# the existing project constraints. GPU and semantic packages are optional.
RUN python -c "from pathlib import Path; import re; lines=Path('requirements.txt').read_text().splitlines(); names={'fastapi','uvicorn','pydantic','pdfplumber','spacy','en-core-web-sm','scikit-learn','numpy','python-multipart'}; key=lambda line: re.split(r'[ =@<>!~]',line,1)[0].lower().replace('_','-'); selected=[line for line in lines if key(line) in names]; assert {key(line) for line in selected} == names, 'Missing runtime dependency pin'; Path('/tmp/runtime.txt').write_text('\n'.join(selected)+'\n'); Path('/tmp/constraints.txt').write_text('\n'.join(line for line in lines if '==' in line and not line.startswith('-'))+'\n')" \
    && python -m pip install --no-cache-dir -c /tmp/constraints.txt -r /tmp/runtime.txt \
    && python -m pip check

COPY app/ app/
COPY static/ static/

EXPOSE 8000

CMD ["sh", "-c", "exec python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --no-access-log"]
