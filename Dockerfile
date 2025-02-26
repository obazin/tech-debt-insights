#Use astral uv Docker image based on alpine 
FROM ghcr.io/astral-sh/uv:python3.13-alpine

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /usr/src/app

RUN apk add git
RUN mkdir -p /repositories 
COPY . /usr/src/app

EXPOSE 5000

CMD ["uv", "run", "app.py"]
