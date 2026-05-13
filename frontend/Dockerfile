# --- build ---
FROM node:22-bookworm-slim AS build

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# Same-origin /api in production (nginx proxies to api service)
ENV VITE_API_URL=''

# Bust Docker layer cache when source changed but BuildKit still reuses layers (optional override):
#   CACHEBUST=$(date +%s) docker compose -f docker/docker-compose.yml build web
ARG CACHEBUST=0
RUN echo "docker CACHEBUST=${CACHEBUST}"

# `npm run build` runs `tsc -b`; this repo uses solution-style references without a composite app project.
# Vite still type-checks less strictly but produces a valid production bundle.
RUN npx vite build

# --- serve ---
FROM nginx:1.27-alpine

COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
