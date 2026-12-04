import importlib
import inspect
import re

from litellm.litellm_core_utils.get_litellm_params import get_litellm_params


credential_name = "github-copilot"
params = get_litellm_params(
    github_copilot_auth_type="per_user_oauth",
    litellm_credential_name=credential_name,
)
assert params.get("litellm_credential_name") == credential_name, params

main = importlib.import_module("litellm.main")
completion_source = inspect.getsource(main.completion)
assert re.search(
    r'"github_copilot_auth_type",\s*"litellm_credential_name",',
    completion_source,
), "completion() must forward credential name into the Responses bridge"

print("GitHub Copilot Responses-bridge credential forwarding verified")
