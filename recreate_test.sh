#!/bin/bash
# 같은 포트(8090)에서 컨테이너를 지우고 새로 띄우는 동안 실패 수 측정
IMG=ghcr.io/a07114a-cell/swdesign-hw2-243308
( for i in $(seq 1 25); do
    curl -s -o /dev/null -w "%{http_code} " localhost:8090/health
    sleep 0.2
  done; echo ) > recreate_result.txt &
sleep 2
docker rm -f solo > /dev/null
docker run -d --name solo -p 8090:5000 $IMG:v0.2.0 > /dev/null
wait
echo "responses: $(cat recreate_result.txt)"
echo "failed responses: $(grep -o '[0-9]\{3\}' recreate_result.txt | grep -vc '^200$')"
