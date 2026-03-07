# 1 - current repo as default - DONE

Let's do this now:
- automation_repo, automation_ref, inventory_repo, inventory_ref - these make it optional and use the current repo (repo in which custom github action is being used) and branch on which action is triggered as default values.

Update the documents, README, codebase and other files for this regard.


# 0 - Input combine

Can we combine ad_hoc_host_pattern and limit_hosts into one input called host_pattern? (If from ansible perspective they both represents the same thing)
- if so, let's implement this.


# 2 - Dynamic inputs

- We need to have conditional checks in the code as well in the testing.
- ex. execution_mode is install_or_upgrade_ansible, playbook_path, inventory_path and every other inputs are optional and not required. But when execution_mode is run_playbook then these parameters are required.
- 
- And so many more input dependencies.


- Also, Can user have dynamically populated github action UI according to above logic?? If possible suggest a way to implement this.


# 3 - Special logging from ansible playbook

- document special way of logging from ansible playbooks.

- later when generating github summary this can be used to put in github summaries and notes.

- this will help user with many use-cases.

- figure-out 2-3 use-cases where this will be very useful. Document it. Prepare examples and document those as well.

- implement the solution/feature.
