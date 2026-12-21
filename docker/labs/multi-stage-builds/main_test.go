package main

import (
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestHandlers(t *testing.T) {
	for _, test := range []struct {
		path string
		body string
	}{
		{"/", "hello from a multi-stage build\n"},
		{"/healthz", "ok\n"},
	} {
		t.Run(test.path, func(t *testing.T) {
			response := httptest.NewRecorder()
			newHandler().ServeHTTP(response, httptest.NewRequest(http.MethodGet, test.path, nil))
			if response.Code != http.StatusOK || response.Body.String() != test.body {
				t.Fatalf("got status %d, body %q", response.Code, response.Body.String())
			}
		})
	}
}
