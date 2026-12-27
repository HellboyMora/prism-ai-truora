FROM python:3.12-slim
WORKDIR /app
COPY server.py ./
COPY execution/prism_*.py ./execution/
COPY dist/ ./dist/
USER 65534
CMD ["python","-B","-u","server.py","--hosted"]
