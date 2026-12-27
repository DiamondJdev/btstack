# syntax=docker/dockerfile:1
# The docs site. It builds from the repository root because the pages come from plugin/ and help/.
FROM node:22-bookworm-slim AS build
WORKDIR /repo/site
COPY site/package.json site/package-lock.json ./
RUN npm ci --omit=dev
COPY . /repo
RUN npm run build

FROM nginxinc/nginx-unprivileged:1.29-alpine
COPY site/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /repo/site/dist /usr/share/nginx/html
EXPOSE 8080
