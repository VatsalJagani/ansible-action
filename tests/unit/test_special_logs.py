from __future__ import annotations

from ansible_action.special_logs import SPECIAL_LOG_PATTERN, SpecialLog, extract_special_logs


class TestSpecialLogPattern:
    """Test the special log pattern regex."""

    def test_pattern_matches_basic_log(self):
        line = "ANSIBLE_ACTION_LOG: Deployment started"
        match = SPECIAL_LOG_PATTERN.search(line)
        assert match is not None
        assert match.group(1) == "Deployment started"

    def test_pattern_matches_with_extra_spaces(self):
        line = "ANSIBLE_ACTION_LOG:    Multiple spaces message"
        match = SPECIAL_LOG_PATTERN.search(line)
        assert match is not None
        # The regex captures with leading spaces, but extract_special_logs strips them
        assert "Multiple spaces message" in match.group(1)

    def test_pattern_matches_with_prefix(self):
        line = "ok: [host1] => ANSIBLE_ACTION_LOG: Task completed successfully"
        match = SPECIAL_LOG_PATTERN.search(line)
        assert match is not None
        assert match.group(1) == "Task completed successfully"

    def test_pattern_matches_multiline_context(self):
        line = '    "msg": "ANSIBLE_ACTION_LOG: Debug message from task"'
        match = SPECIAL_LOG_PATTERN.search(line)
        assert match is not None
        assert match.group(1) == 'Debug message from task"'

    def test_pattern_does_not_match_without_marker(self):
        line = "This is a regular log line"
        match = SPECIAL_LOG_PATTERN.search(line)
        assert match is None

    def test_pattern_case_sensitive(self):
        line = "ansible_action_log: lowercase should not match"
        match = SPECIAL_LOG_PATTERN.search(line)
        assert match is None


class TestExtractSpecialLogs:
    """Test the extract_special_logs function."""

    def test_extract_no_special_logs(self):
        lines = [
            "PLAY [Deploy application] *****",
            "TASK [Setup] *****",
            "ok: [host1]",
        ]
        result = extract_special_logs(lines)
        assert result == []

    def test_extract_single_special_log(self):
        lines = [
            "PLAY [Deploy application] *****",
            "ANSIBLE_ACTION_LOG: Starting deployment",
            "TASK [Setup] *****",
        ]
        result = extract_special_logs(lines)
        assert len(result) == 1
        assert result[0].message == "Starting deployment"
        assert result[0].line_number == 2

    def test_extract_multiple_special_logs(self):
        lines = [
            "PLAY [Deploy application] *****",
            "ANSIBLE_ACTION_LOG: Starting deployment",
            "TASK [Setup] *****",
            "ok: [host1]",
            "ANSIBLE_ACTION_LOG: Database backup completed",
            "TASK [Deploy] *****",
            "ANSIBLE_ACTION_LOG: Application deployed to production",
        ]
        result = extract_special_logs(lines)
        assert len(result) == 3
        assert result[0].message == "Starting deployment"
        assert result[0].line_number == 2
        assert result[1].message == "Database backup completed"
        assert result[1].line_number == 5
        assert result[2].message == "Application deployed to production"
        assert result[2].line_number == 7

    def test_extract_from_debug_output(self):
        lines = [
            'ok: [host1] => {',
            '    "msg": "ANSIBLE_ACTION_LOG: Custom debug message"',
            "}",
        ]
        result = extract_special_logs(lines)
        assert len(result) == 1
        assert "Custom debug message" in result[0].message

    def test_extract_from_shell_output(self):
        lines = [
            "changed: [host1] => (item=service1)",
            "stdout: ANSIBLE_ACTION_LOG: Service restarted successfully",
        ]
        result = extract_special_logs(lines)
        assert len(result) == 1
        assert result[0].message == "Service restarted successfully"

    def test_extract_handles_empty_list(self):
        result = extract_special_logs([])
        assert result == []

    def test_extract_strips_whitespace(self):
        lines = [
            "ANSIBLE_ACTION_LOG:    Whitespace before   ",
        ]
        result = extract_special_logs(lines)
        assert len(result) == 1
        assert result[0].message == "Whitespace before"

    def test_special_log_dataclass(self):
        log = SpecialLog(message="Test message", line_number=42)
        assert log.message == "Test message"
        assert log.line_number == 42

    def test_extract_from_realistic_ansible_output(self):
        lines = [
            "",
            "PLAY [Deploy web application] **********",
            "",
            "TASK [Gathering Facts] **********",
            "ok: [webserver1]",
            "",
            "TASK [Backup database] **********",
            "ANSIBLE_ACTION_LOG: Starting database backup for production",
            "changed: [webserver1]",
            "",
            "TASK [Stop application] **********",
            "changed: [webserver1]",
            "",
            "TASK [Deploy new version] **********",
            "ANSIBLE_ACTION_LOG: Deploying version 2.5.0 to production environment",
            "changed: [webserver1]",
            "",
            "TASK [Start application] **********",
            "changed: [webserver1]",
            "",
            "TASK [Health check] **********",
            'ok: [webserver1] => {',
            '    "msg": "ANSIBLE_ACTION_LOG: Application health check passed"',
            "}",
            "",
            "PLAY RECAP **********",
            "webserver1 : ok=6 changed=4 unreachable=0 failed=0 skipped=0 rescued=0 ignored=0",
        ]
        result = extract_special_logs(lines)
        assert len(result) == 3
        assert result[0].message == "Starting database backup for production"
        assert result[0].line_number == 8
        assert result[1].message == "Deploying version 2.5.0 to production environment"
        assert result[1].line_number == 15
        assert "Application health check passed" in result[2].message
        assert result[2].line_number == 23
