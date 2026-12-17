# PIXELPIT — лек образ с node + python3 + bash, за curl-стрийминг на toys-овете.
FROM node:20-slim

# python3 и bash за анимациите
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 bash ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app

ENV PORT=3000
EXPOSE 3000

CMD ["node", "server.js"]
