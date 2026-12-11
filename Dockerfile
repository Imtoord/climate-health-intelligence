FROM node:22-bookworm-slim
WORKDIR /app
COPY package.json server.mjs geo-sources.mjs ./
COPY web ./web
USER node
EXPOSE 8080
ENV HOST=0.0.0.0
CMD ["node","server.mjs"]
