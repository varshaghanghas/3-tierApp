# base python image
FROM python:3.11-alpine

# install build dependencies for Postgresql adapter
RUN apk add --no-cache gcc musl-dev postgresql-dev

# Working dir
WORKDIR /app

# Install app dependencies
RUN pip install --no-cache-dir flask psycopg2-binary redis

# copy the application source code
COPY app.py .

# expose internal port
EXPOSE 5000

# start the flask dev server
CMD ["python", "app.py"]