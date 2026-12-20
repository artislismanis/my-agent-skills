# Review instructions

People install these plugins from `main`, so a fault reaches them with no release step. A plugin that fails to install, or a hook that breaks a session, is always Important.

- A change to the files of a plugin needs a higher `version` in its `plugin.json`, in the same PR. Without it, nobody gets the update.
- A new, moved or removed plugin needs the same change in `README.md` and `.claude-plugin/marketplace.json`.
- The `description` of a skill decides when it loads. Check that it still says what the skill does and when to use it.
- A hook runs in every repo a person opens. Check it from another folder, and with its tools missing.
- A rule must not contradict another rule that loads beside it.
- Work taken from elsewhere needs its source and licence in the `README.md` of the plugin.
- A claim about behaviour needs a file and a line as proof.
- Skip files copied from another project, and anything the pre-commit hooks check.
- Style and naming are a Nit. Report five of those at most.
