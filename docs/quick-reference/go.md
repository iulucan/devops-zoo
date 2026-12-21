# Go for DevOps — quick reference

**Why here:** Go is useful for small CLIs, HTTP services, Kubernetes tooling,
and automation. Start with the existing service rather than a large framework:
[source](../../docker/labs/multi-stage-builds/main.go),
[tests](../../docker/labs/multi-stage-builds/main_test.go),
[Docker build](../../docker/labs/multi-stage-builds/Dockerfile).

## Daily commands

Run from `docker/labs/multi-stage-builds` unless stated otherwise:

```bash
go version
go fmt ./...                         # format source; changes files
go vet ./...                         # inspect common mistakes
go test ./...                        # all packages in this module
go test -race -count=1 -v ./...       # race checks; do not reuse test results
go test -run '^TestHandlers$' -v .    # focused test
go test -cover ./...                 # coverage is feedback, not proof of correctness
go run .                            # start server; Ctrl+C stops it
PORT=9090 go run .                   # configuration through environment
# In another terminal: curl --fail http://localhost:9090/healthz
go build -o /tmp/devops-hello .       # build for the current OS/architecture
go mod tidy                         # reconcile go.mod/go.sum; inspect the diff
```

The race detector requires a supported platform and C toolchain. A binary
built for Linux does not run directly on macOS. Cross-build explicitly when
needed: `GOOS=linux GOARCH=amd64 CGO_ENABLED=0 go build -o /tmp/hello-linux .`.

## Read the language

| Concept | Small reminder |
|---|---|
| Module / package | `go.mod` identifies a module; source files declare a package |
| Entry point | Executable uses `package main` and `func main()` |
| Variables | `name := "devops"` infers a type inside a function |
| Struct | Group named fields; the service configures an `http.Server` |
| Interface | Behavior expressed through methods; `http.Handler` has `ServeHTTP` |
| Error | Check returned `err`; `if err != nil { return err }` |
| `defer` | Schedule cleanup on function return, e.g. `defer file.Close()` |
| Goroutine | `go work()` starts concurrent work; manage lifetime and cancellation |
| Context | Carry deadlines/cancellation through request and worker code |
| Table-driven test | A slice of cases + loop; used by `TestHandlers` |

## Tiny environment-driven program

Save as `/tmp/devops-greeting.go`, then run
`LAB_NAME=platform go run /tmp/devops-greeting.go`:

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	name := os.Getenv("LAB_NAME")
	if name == "" {
		name = "devops"
	}
	fmt.Printf("hello %s\n", name)
}
```

Expected: `hello platform`; without `LAB_NAME`, `hello devops`.

## Practical habits

Handle errors; include useful context with `fmt.Errorf("read config: %w", err)`.
Keep configuration in environment/flags and secrets out of logs. Give HTTP
requests timeouts and close response bodies. Stop goroutines with context
cancellation; synchronize shared writes. In handlers, `httptest` tests behavior
without binding a real port. Commit dependency metadata when it changes.

The current service illustrates routing, environment configuration, an HTTP
timeout, and handler tests. Graceful shutdown remains a separate next exercise.
Suggested order: **syntax → errors/files → HTTP/tests → context/shutdown → CLI**.

Official: [getting started](https://go.dev/doc/tutorial/getting-started),
[Go command](https://pkg.go.dev/cmd/go),
[net/http](https://pkg.go.dev/net/http),
[context](https://pkg.go.dev/context).
