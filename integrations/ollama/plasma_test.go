package launch

import (
	"strings"
	"testing"
)

func countEnv(env []string, key string) (int, string) {
	n, val := 0, ""
	for _, e := range env {
		if strings.HasPrefix(e, key+"=") {
			n++
			val = strings.TrimPrefix(e, key+"=")
		}
	}
	return n, val
}

func TestPlasmaLaunchEnvReplacesInheritedValues(t *testing.T) {
	t.Setenv("OPENAI_API_KEY", "sk-user-real-key")
	t.Setenv("OPENAI_BASE_URL", "https://api.example.test/v1")
	t.Setenv("OPENAI_MODEL", "old-model")

	env := plasmaLaunchEnv("deepseek-v4.1-flash:1214-cloud")

	if n, v := countEnv(env, "OPENAI_API_KEY"); n != 1 || v != "ollama" {
		t.Fatalf("OPENAI_API_KEY = %q (count %d), want ollama", v, n)
	}
	if n, v := countEnv(env, "OPENAI_BASE_URL"); n != 1 || !strings.HasSuffix(v, "/v1") {
		t.Fatalf("OPENAI_BASE_URL = %q (count %d), want one value ending in /v1", v, n)
	}
	if n, v := countEnv(env, "OPENAI_MODEL"); n != 1 || v != "deepseek-v4.1-flash:1214-cloud" {
		t.Fatalf("OPENAI_MODEL = %q (count %d)", v, n)
	}
}

func TestPlasmaLaunchArgsPassModelAndKeepUserFlags(t *testing.T) {
	args := plasmaLaunchArgs("bonsai2-27b", []string{"--permission-mode", "yolo", "-p", "hi"})
	joined := strings.Join(args, " ")
	if !strings.Contains(joined, "--model bonsai2-27b") || !strings.Contains(joined, "--base-url") {
		t.Fatalf("args = %v", args)
	}
	if !strings.HasSuffix(joined, "--permission-mode yolo -p hi") {
		t.Fatalf("user args must come last: %v", args)
	}
	explicit := strings.Join(plasmaLaunchArgs("m1", []string{"--model", "user-model"}), " ")
	if strings.Contains(explicit, "m1") || strings.Contains(explicit, "--model") {
		t.Fatalf("explicit --model must not be duplicated: %v", explicit)
	}
	withBase := plasmaLaunchArgs("m1", []string{"--base-url", "http://other/v1"})
	for _, a := range withBase {
		if a == "--base-url" {
			t.Fatalf("explicit --base-url must not be duplicated: %v", withBase)
		}
	}
}
