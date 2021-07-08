
# syntax=docker/dockerfile:1

FROM python:3.8-slim-buster
RUN echo "I am a happy container in a scaled service task"

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip3 install -r requirements.txt

COPY . .

EXPOSE 5000

CMD [ "python3", "-m" , "flask", "run", "--host=0.0.0.0"]
