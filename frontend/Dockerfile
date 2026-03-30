FROM node:18-alpine as build-stage

WORKDIR /app

COPY package*.json ./

RUN npm ci

COPY . .

RUN npm run build

FROM alpine:3.19 as production-stage

COPY --from=build-stage /app/dist /usr/share/nginx/html_build

CMD ["sh", "-c", "cp -r /usr/share/nginx/html_build/* /usr/share/nginx/html/ && echo 'Frontend files copied' && tail -f /dev/null"]
