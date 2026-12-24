include "common" {
  path = find_in_parent_folders("common.hcl")
}

include "version" {
  path   = find_in_parent_folders("_module_version.hcl")
  expose = true
}

terraform {
  before_hook "require_scp_targets" {
    commands = ["plan", "apply", "destroy", "import"]
    execute  = ["bash", "${get_terragrunt_dir()}/validate-targets.sh"]
  }

  source = "git::https://git@github.com/cloudon-one/aws-terraform-modules.git//aws-terraform-scp?ref=${include.version.locals.module_ref}"
}

locals {
  common_vars   = yamldecode(file(find_in_parent_folders("vars.yaml")))
  resource      = basename(get_terragrunt_dir())
  account       = basename(dirname(get_terragrunt_dir()))
  resource_vars = local.common_vars["Environments"]["${local.account}"]["Resources"]["${local.resource}"]
}

# The pinned module reads files from its cache directory. Supply absolute paths.
inputs = merge(local.resource_vars["inputs"], {
  policies = [for policy in local.resource_vars.inputs.policies : merge(policy, {
    content    = "${get_terragrunt_dir()}/${policy.content}"
    target_ids = [for binding in policy.target_ids : get_env(binding, "")]
  })]
})
