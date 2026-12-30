# Plasma Terms of Use

Policy version: 1.0 — effective 2026-12-30

These Terms of Use ("Terms") govern your use of the Plasma command-line coding agent and its
installers ("Plasma", "the Software"), distributed from https://github.com/dareljohnson/plasma.

By installing or using Plasma you agree to these Terms, the [Privacy Policy](PRIVACY_POLICY.md)
(including its GDPR section) and the [Data Usage Policy](DATA_USAGE.md). If you do not agree,
do not install or use Plasma.

## 1. License

Plasma is free and open-source software licensed under the GNU Affero General Public License
v3.0 (AGPL-3.0) — see the `LICENSE` file. These Terms do not replace or restrict the rights the
AGPL-3.0 grants you; where the AGPL-3.0 conflicts with these Terms, the AGPL-3.0 prevails for
the Software itself.

## 2. The Software is provided "as is"

Plasma is provided "AS IS", without warranty of any kind, express or implied, including
merCHANTABILITY, fitness for a particular purpose and non-infringement. You use it at your own
risk. The maintainers do not warrant that the Software is error-free, that it will not lose or
alter files, or that output produced by an AI model is accurate or fit for any purpose.

## 3. You are responsible for what the agent does

Plasma can read and write files, run shell commands, fetch web pages and call external tools
(MCP servers) in the workspace you point it at. You choose the permission mode (`ask`,
`accept-edits`, `yolo`, `plan`) and approve or deny each gated action. Review approvals and
keep backups of important work. Do not run Plasma with `yolo` on data you cannot afford to
lose or on systems you do not own or administer.

## 4. Third-party services

Plasma connects to the model provider you configure (for example Anthropic, OpenAI, OpenRouter,
a local kindi or Ollama server) and, if you enable them, to GitHub (release downloads, optional
error reports, skill installation) and to URLs fetched with the `web_fetch` tool. Your use of
those services is governed by their own terms and privacy policies. API keys and credentials
are supplied by you through environment variables and are never sent anywhere other than the
provider you configure.

## 5. Acceptable use

You agree not to use Plasma to break the law, to infringe the rights of others, to violate the
terms of any model provider or third-party service, or to circumvent the permissions or
security controls of systems you do not own or are not authorized to test.

## 6. Limitation of liability

To the maximum extent permitted by applicable law, the maintainers and contributors are not
liable for any indirect, incidental, special, consequential or punitive damages, or for any
loss of data, profits or goodwill, arising from your use of Plasma. This does not exclude
liability that cannot be excluded under applicable law.

## 7. Consent record

When you accept these policies during setup, the installer stores a local consent record
(`consent.txt` in the install root) containing the policy version and the acceptance time.
It stays on your machine and is not transmitted.

## 8. Changes to these Terms

New versions of the policies are published in this directory with a new policy version
number. Material changes are noted in the repository release notes. Continuing to use a new
release of Plasma after a policy update constitutes acceptance of the updated policies.

## 9. Contact

Questions about these Terms: open an issue at https://github.com/dareljohnson/plasma/issues.
