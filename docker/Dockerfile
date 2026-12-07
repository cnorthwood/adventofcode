FROM python:3.15

RUN apt-get update \
    && apt-get install -y --no-install-recommends hyperfine \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir --root-user-action=ignore z3-solver shapely scipy numpy

# we run with python3 -S to skip site.py (~2ms startup), so put site-packages
# on the path directly to keep third-party imports working
ENV PYTHONPATH=/usr/local/lib/python3.15/site-packages

ADD entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

CMD ["/entrypoint.sh"]
