# Development image: runs `next dev`; code changes arrive through `docker compose watch`.
FROM node:24-slim

WORKDIR /srv
ENV NEXT_TELEMETRY_DISABLED=1

# Dependencies first, so code changes don't reinstall them.
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY . .

EXPOSE 3000
CMD ["npm", "run", "dev", "--", "--hostname", "0.0.0.0"]
