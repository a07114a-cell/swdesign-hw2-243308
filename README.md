# swdesign-hw2-243308: 좌석 예약 API 릴리스 자동화와 블루그린 배포

## 서비스
- `GET /health` : 상태와 판 번호 (예: `{"status":"ok","version":"0.1.0"}`)
- `GET /seats` : 빈 좌석 목록
- 기능 깃발 `FEATURE_FLOOR` (v0.2.0~): `on`이면 /seats에 좌석 층(floor) 정보 추가, 기본 `off`

## 1. 릴리스
v로 시작하는 태그를 push하면 `.github/workflows/release.yml`이 실행된다.
test 잡(pytest)이 통과했을 때만(`needs: test`) release 잡이 이미지를 빌드해
`ghcr.io/a07114a-cell/swdesign-hw2-243308:<태그>`로 올린다.

```bash
git tag v0.1.0 && git push origin v0.1.0
git tag v0.2.0 && git push origin v0.2.0
```
테스트가 실패하는 판(v0.3.0)은 release 잡이 건너뛰어져 이미지가 올라가지 않는다.

## 2. 컨테이너 실행
```bash
IMG=ghcr.io/a07114a-cell/swdesign-hw2-243308
docker pull $IMG:v0.1.0 && docker pull $IMG:v0.2.0
docker network create hw2net
docker run -d --name blue  --network hw2net -p 8081:5000 $IMG:v0.1.0
docker run -d --name green --network hw2net -p 8082:5000 $IMG:v0.2.0
mkdir -p ~/swdesign/deploy-hw2
printf 'server {\n    listen 80;\n    location / {\n        proxy_pass http://blue:5000;\n    }\n}\n' > ~/swdesign/deploy-hw2/default.conf
docker run -d --name proxy --network hw2net -p 8080:80 \
  -v ~/swdesign/deploy-hw2:/etc/nginx/conf.d:ro nginx:alpine
curl -s localhost:8080/health
```
사용자는 8080(프록시)으로만 접속한다.

## 3. 전환
```bash
bash switch.sh green
```
`switch.sh`는 대상의 `/health`가 ok일 때만 nginx 설정을 바꾸고 reload한다.
아니면 `health check failed: keep current target`을 출력하고 전환하지 않는다.
전환하는 동안 0.2초 간격으로 25번 요청해 실패한 응답 수를 출력한다.

비교용 같은 포트 재생성 측정: `bash recreate_test.sh` (8090 포트의 solo 컨테이너 사용)

## 4. 되돌리기
```bash
time bash switch.sh blue
```

## 기능 깃발 켜고 끄기 (이미지 다시 빌드 없음)
```bash
docker rm -f green
docker run -d --name green --network hw2net -p 8082:5000 -e FEATURE_FLOOR=on $IMG:v0.2.0
curl -s localhost:8082/seats
```
`FEATURE_FLOOR=off`(또는 생략)로 다시 실행하면 기능이 꺼진다.

## 정리
```bash
docker rm -f proxy blue green solo
docker network rm hw2net
```
