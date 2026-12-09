FROM node:20-slim

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm install --legacy-peer-deps

EXPOSE 3000

CMD ["npm", "start"]
