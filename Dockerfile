# Build the existing static/React frontend.
FROM node:22-alpine AS frontend
WORKDIR /workspace/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Build the Java API and package the frontend into Spring Boot's static resources.
FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /workspace
COPY pom.xml ./
COPY src ./src
COPY --from=frontend /workspace/frontend/dist ./src/main/resources/static
RUN mvn -B -DskipTests package

# Small production runtime.
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /workspace/target/dragonslayer-backend-1.0.0.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75.0", "-jar", "/app/app.jar"]
