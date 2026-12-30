// Ollama launch integration for Plasma (https://github.com/dareljohnson/plasma).
//
// Ollama builds its `ollama launch` integrations into the binary (cmd/launch/registry.go), so
// `ollama launch plasma` requires this runner to be compiled into Ollama. See README.md beside
// this file for the registry entry and build steps.
//
// The integration writes no settings file: this launch's values go to the Plasma child process
// only, using the OpenAI-compatible variables Ollama's env-based integrations already use:
//
//	OPENAI_API_KEY=ollama          (placeholder; never the user's real key)
//	OPENAI_BASE_URL=<host>/v1      (Ollama's OpenAI-compatible endpoint)
//	OPENAI_MODEL=<model>
//
// Plasma reads exactly these variables (src/cli/config.blood), so no Plasma configuration changes.
package launch

import (
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"

	"github.com/ollama/ollama/envconfig"
)

// Plasma runs the Plasma AI coding agent harness against Ollama's OpenAI-compatible endpoint.
type Plasma struct{}

// String is the integration's display name.
func (p *Plasma) String() string { return "Plasma" }

// plasmaBaseURL is Ollama's OpenAI-compatible base URL.
func plasmaBaseURL() string {
	return strings.TrimRight(envconfig.Host().String(), "/") + "/v1"
}

// plasmaUpsertEnv sets key=value in env, replacing every existing entry for key.
func plasmaUpsertEnv(env []string, key, value string) []string {
	prefix := key + "="
	out := make([]string, 0, len(env)+1)
	for _, entry := range env {
		if !strings.HasPrefix(entry, prefix) {
			out = append(out, entry)
		}
	}
	return append(out, prefix+value)
}

// plasmaLaunchEnv is the child environment: this launch's endpoint and model, and no inherited key.
func plasmaLaunchEnv(model string) []string {
	env := os.Environ()
	env = plasmaUpsertEnv(env, "OPENAI_API_KEY", "ollama")
	env = plasmaUpsertEnv(env, "OPENAI_BASE_URL", plasmaBaseURL())
	if model != "" {
		env = plasmaUpsertEnv(env, "OPENAI_MODEL", model)
	}
	return env
}

// plasmaHasFlag reports whether any of names (or a name=value form) is already in args.
func plasmaHasFlag(args []string, names ...string) bool {
	for _, a := range args {
		for _, n := range names {
			if a == n || strings.HasPrefix(a, n+"=") {
				return true
			}
		}
	}
	return false
}

// plasmaLaunchArgs passes the endpoint and model unless the user already set them after `--`,
// then appends the user's arguments unchanged.
func plasmaLaunchArgs(model string, args []string) []string {
	out := make([]string, 0, len(args)+6)
	if !plasmaHasFlag(args, "--base-url") {
		out = append(out, "--base-url", plasmaBaseURL())
	}
	if model != "" && !plasmaHasFlag(args, "--model") {
		out = append(out, "--model", model)
	}
	return append(out, args...)
}

// findPlasmaBinary looks for plasma on PATH, then in Plasma's installer locations.
func findPlasmaBinary() (string, error) {
	if exe, err := exec.LookPath("plasma"); err == nil {
		return exe, nil
	}
	home, err := os.UserHomeDir()
	if err != nil {
		return "", err
	}
	var candidates []string
	switch runtime.GOOS {
	case "windows":
		local := os.Getenv("LOCALAPPDATA")
		if local == "" {
			local = filepath.Join(home, "AppData", "Local")
		}
		candidates = []string{
			filepath.Join(local, "Programs", "Plasma", "bin", "plasma.exe"),
			filepath.Join(home, ".local", "bin", "plasma.exe"),
		}
	default:
		candidates = []string{
			filepath.Join(home, ".local", "bin", "plasma"),
			filepath.Join(home, ".local", "plasma", "bin", "plasma"),
		}
	}
	for _, c := range candidates {
		if st, err := os.Stat(c); err == nil && !st.IsDir() {
			return c, nil
		}
	}
	return "", fmt.Errorf("plasma binary not found on PATH or in %s", strings.Join(candidates, ", "))
}

// Run starts Plasma connected to Ollama's OpenAI-compatible endpoint (Runner interface).
func (p *Plasma) Run(model string, _ []LaunchModel, args []string) error {
	exe, err := findPlasmaBinary()
	if err != nil {
		return fmt.Errorf("plasma is not installed: %w", err)
	}
	cmd := exec.Command(exe, plasmaLaunchArgs(model, args)...)
	cmd.Stdin = os.Stdin
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	cmd.Env = plasmaLaunchEnv(model)
	return cmd.Run()
}
