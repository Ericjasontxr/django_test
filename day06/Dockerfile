FROM python:3.11

RUN apt-get update
RUN apt-get install -y gcc g++
RUN apt-get install -y vim

RUN mkdir -p /app
COPY . /app/day06

WORKDIR /app/day06
RUN pip install --upgrade pip --index-url https://pypi.tuna.tsinghua.edu.cn/simple
RUN pip install -i https://pypi.tuna.tsinghua.edu.cn/simple  -r requirements.txt

EXPOSE 8000

#CMD ["python","manage.py","runserver","0.0.0.0:8000"]

CMD ["uwsgi","--ini","uwsgi.ini"]


