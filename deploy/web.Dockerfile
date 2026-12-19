# GreenMTM web page for a server: build the React app, then serve it with Caddy, which also
# proxies /api/v1 to the engine (same origin, like the dev server) and gets HTTPS on its own.
# Built by deploy/docker-compose.prod.yml from the repo root.
FROM node:22-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM caddy:2-alpine
COPY deploy/Caddyfile /etc/caddy/Caddyfile
COPY --from=build /app/dist /srv
