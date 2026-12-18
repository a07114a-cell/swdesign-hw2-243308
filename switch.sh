#!/bin/bash
# usage: bash switch.sh green   (or blue)
TARGET=$1
CONF=$HOME/swdesign/deploy-hw2/default.conf

# 1) 전환 전에 대상의 /health 확인
if ! docker exec proxy wget -qO- -T 2 http://$TARGET:5000/health | grep -q '"ok"'; then
  echo "health check failed: keep current target"
  exit 1
fi
echo "health ok: $TARGET"

# 2) 전환하는 동안 0.2초마다 요청 25번
( for i in $(seq 1 25); do
    curl -s -o /dev/null -w "%{http_code} " localhost:8080/health
    sleep 0.2
  done; echo ) > switch_result.txt &
sleep 2

# 3) 대상 바꾸고 reload (걸린 시간 측정)
START=$(date +%s.%N)
sed -i "s#http://[a-z]*:5000#http://$TARGET:5000#" $CONF
docker exec proxy nginx -s reload > /dev/null 2>&1
END=$(date +%s.%N)
echo "switched to $TARGET (switch took $(echo "$END - $START" | bc) s)"

wait
echo "responses: $(cat switch_result.txt)"
echo "failed responses: $(grep -o '[0-9]\{3\}' switch_result.txt | grep -vc '^200$')"
