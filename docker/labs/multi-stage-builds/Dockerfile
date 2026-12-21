FROM golang:1.26 AS source
WORKDIR /src
COPY go.mod ./
COPY *.go ./

FROM source AS test
RUN go test -v ./...

FROM test AS build
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /app .

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /app /app
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/app"]
