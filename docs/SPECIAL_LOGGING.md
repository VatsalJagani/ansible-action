# Special Logging in Ansible Playbooks

This guide explains how to use the special logging mechanism to capture custom messages from your Ansible playbooks and display them in the GitHub Actions summary.

## Overview

The ansible-action supports a special logging pattern that allows you to mark specific messages in your Ansible tasks to be captured and displayed prominently in the GitHub Actions step summary. This is useful for:

- Highlighting important deployment milestones
- Tracking critical operational steps
- Providing custom status updates
- Recording version information or configuration details

## Usage Pattern

To create a special log entry, output a line containing the marker `ANSIBLE_ACTION_LOG:` followed by your message. This marker can be used in any Ansible task that produces output.

### Basic Syntax

```
ANSIBLE_ACTION_LOG: Your custom message here
```

The marker is **case-sensitive** and must be in uppercase: `ANSIBLE_ACTION_LOG:`

## Examples

### Example 1: Using debug Module

The simplest way to create special logs is with the `debug` module:

```yaml
- name: Log deployment start
  debug:
    msg: "ANSIBLE_ACTION_LOG: Starting deployment to production environment"

- name: Deploy application
  # ... your deployment tasks ...

- name: Log deployment completion
  debug:
    msg: "ANSIBLE_ACTION_LOG: Deployment completed successfully - version {{ app_version }}"
```

### Example 2: Using shell/command Output

You can also create special logs from shell commands:

```yaml
- name: Database backup
  shell: |
    backup_file=$(backup_database.sh)
    echo "ANSIBLE_ACTION_LOG: Database backup created: $backup_file"
  register: backup_result

- name: Display backup result
  debug:
    msg: "{{ backup_result.stdout }}"
```

### Example 3: Conditional Logging

Log special messages based on conditions:

```yaml
- name: Health check
  uri:
    url: "https://{{ inventory_hostname }}/health"
    return_content: yes
  register: health_check

- name: Log health status
  debug:
    msg: "ANSIBLE_ACTION_LOG: Health check {{ 'passed' if health_check.status == 200 else 'failed' }}"

- name: Log version info
  debug:
    msg: "ANSIBLE_ACTION_LOG: Deployed version {{ app_version }} to {{ inventory_hostname }}"
  when: app_version is defined
```

### Example 4: Within a Role

You can use special logs within roles to track role execution:

```yaml
# roles/deploy/tasks/main.yml
- name: Log role start
  debug:
    msg: "ANSIBLE_ACTION_LOG: Starting application deployment role"

- name: Pre-deployment backup
  include_tasks: backup.yml

- name: Deploy application
  include_tasks: deploy.yml

- name: Log role completion
  debug:
    msg: "ANSIBLE_ACTION_LOG: Application deployment role completed"
```

### Example 5: Loop Tracking

Track progress through loops:

```yaml
- name: Deploy to multiple regions
  include_tasks: deploy_region.yml
  loop: "{{ regions }}"
  loop_control:
    loop_var: region

# deploy_region.yml
- name: Log region deployment
  debug:
    msg: "ANSIBLE_ACTION_LOG: Deploying to region {{ region.name }}"
```

## Complete Playbook Example

Here's a complete example showing various uses of special logging:

```yaml
---
- name: Deploy Web Application
  hosts: webservers
  become: yes
  vars:
    app_version: "2.5.0"

  tasks:
    - name: Log deployment initiation
      debug:
        msg: "ANSIBLE_ACTION_LOG: Starting deployment of application version {{ app_version }}"
      run_once: yes

    - name: Create database backup
      shell: |
        backup_file="/backups/db_$(date +%Y%m%d_%H%M%S).sql"
        mysqldump -u {{ db_user }} app_database > "$backup_file"
        echo "ANSIBLE_ACTION_LOG: Database backup completed: $backup_file"
      register: backup_output
      run_once: yes

    - name: Display backup result
      debug:
        msg: "{{ backup_output.stdout_lines | last }}"
      run_once: yes

    - name: Stop application service
      systemd:
        name: myapp
        state: stopped

    - name: Log deployment to each host
      debug:
        msg: "ANSIBLE_ACTION_LOG: Deploying version {{ app_version }} to {{ inventory_hostname }}"

    - name: Copy application files
      copy:
        src: "/tmp/builds/myapp-{{ app_version }}.tar.gz"
        dest: /opt/myapp/

    - name: Extract application
      unarchive:
        src: "/opt/myapp/myapp-{{ app_version }}.tar.gz"
        dest: /opt/myapp/current/
        remote_src: yes

    - name: Start application service
      systemd:
        name: myapp
        state: started

    - name: Wait for application
      wait_for:
        port: 8080
        delay: 5
        timeout: 60

    - name: Health check
      uri:
        url: "http://localhost:8080/health"
        return_content: yes
      register: health
      retries: 3
      delay: 10

    - name: Log health check result
      debug:
        msg: "ANSIBLE_ACTION_LOG: Application health check passed on {{ inventory_hostname }}"
      when: health.status == 200

    - name: Log completion
      debug:
        msg: "ANSIBLE_ACTION_LOG: Production deployment completed successfully - all hosts healthy"
      run_once: yes
```

## GitHub Actions Summary

When you use special logs in your playbooks, they will automatically appear in a dedicated "Special Logs" section in the GitHub Actions step summary, like this:

```markdown
### 📝 Special Logs

Custom log messages captured from playbook execution:

- Starting deployment of application version 2.5.0
- Database backup completed: /backups/db_20260308_143022.sql
- Deploying version 2.5.0 to web1.example.com
- Deploying version 2.5.0 to web2.example.com
- Application health check passed on web1.example.com
- Application health check passed on web2.example.com
- Production deployment completed successfully - all hosts healthy
```

## Security Considerations

**Important**: The ansible-action automatically redacts sensitive information from special logs before displaying them in the summary. Patterns like `password=`, `api_key=`, `token=`, `secret=`, and similar sensitive key-value pairs will be masked.

Example:
```yaml
# This log message:
- debug:
    msg: "ANSIBLE_ACTION_LOG: Connected with api_key=abc123 password=secret"

# Will be displayed as:
- Connected with api_key=*** password=***
```

However, you should still avoid intentionally logging sensitive information. Use Ansible vault for secrets and avoid echoing passwords or tokens.

## Best Practices

1. **Use sparingly**: Reserve special logs for genuinely important events. Too many special logs can clutter the summary.

2. **Be concise**: Keep messages brief and focused on the key information.

3. **Use descriptive messages**: Include relevant context like version numbers, hostnames, or timestamps.

4. **Group related logs**: Use `run_once: yes` when the message applies to the entire playbook run, not individual hosts.

5. **Include status**: Make it clear whether actions succeeded or failed.

6. **Version tracking**: Include version numbers when deploying applications.

7. **Environment indication**: Mention the environment (production, staging, etc.) when relevant.

## Technical Details

- **Pattern**: `ANSIBLE_ACTION_LOG:` (case-sensitive, must be uppercase)
- **Format**: The marker can appear anywhere in a line; the message is everything after the colon
- **Whitespace**: Leading/trailing whitespace in messages is automatically trimmed
- **Redaction**: Sensitive key-value patterns are automatically masked
- **Order**: Special logs appear in the summary in the order they were encountered during playbook execution
- **No line limit**: There's no artificial limit on the number of special logs, but readability decreases with too many entries

## Compatibility

Special logging works with:
- All execution modes: `run_playbook` and `run_ad_hoc_command`
- All Ansible versions supported by the action
- All supported task modules that produce output (debug, shell, command, script, etc.)
- Both localhost and remote host execution
- Parallel task execution (each special log is captured independently)

## Troubleshooting

**Q: My special logs aren't appearing in the summary**
- Verify the marker is uppercase: `ANSIBLE_ACTION_LOG:` not `ansible_action_log:`
- Ensure the message is actually being output (check raw logs)
- Confirm the colon `:` immediately follows the marker

**Q: My special log message is truncated**
- Check if sensitive patterns are being redacted (look for `***`)
- Verify no special characters are breaking the output parsing

**Q: Special logs appear multiple times**
- This is expected when tasks run on multiple hosts
- Use `run_once: yes` to output a message only once per playbook

**Q: Can I use special logs in handlers?**
- Yes, any task output can include special logs, including handlers
