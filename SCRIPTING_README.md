# Terraform Plan Validator Script

## Overview
This script validates Terraform plan JSON files to ensure they meet specific safety criteria before applying changes.

## Validation Rules
The script checks that:
1. ✓ Plans only contain `create` or `modify` actions
2. ✓ `modify` actions ONLY change the `tags` attribute
3. ✓ Within `tags`, ONLY the `GitCommitHash` tag is modified
4. ✗ Plans with `delete` or other actions are rejected

## Requirements
- Python 3.6 or higher (uses built-in libraries only)

## Usage

### Basic Usage
```bash
python script.py <path-to-tfplan.json>
```

### Examples
```bash
# Validate a single plan file
python script.py tfplan.json

# Test against multiple files
python script.py valid-plan.tfplan
python script.py invalid-plan.tfplan
```

### Exit Codes
- `0` - Plan is valid and can proceed
- `1` - Plan is invalid or error occurred

### Output Format

**Valid Plan:**
```
✓ PLAN VALIDATION PASSED
The terraform plan is valid and can proceed with apply.
```

**Invalid Plan:**
```
✗ PLAN VALIDATION FAILED

Validation Errors:
  ERROR: Resource 'aws_instance.example[2]' has forbidden action: 'delete'
  ACTION REQUIRED: Plan contains 'delete' operation which is not allowed. Plan must not proceed.

The terraform plan must NOT proceed with apply.
```

## Testing

To test the script against all test files in a directory:

```bash
# Test all .tfplan files
for file in *.tfplan; do
    echo "Testing: $file"
    python script.py "$file"
    echo "---"
done
```

## Implementation Notes

The script:
- Parses the `resource_changes` array from the Terraform plan JSON
- Validates each resource's actions
- For `modify` actions, deep-compares `before` and `after` states
- Identifies which attributes and tags are being changed
- Provides clear error messages indicating what needs to be fixed

## Alternative Language Versions

While this implementation is in Python, the same logic can be implemented in:
- **Bash** (using `jq` for JSON parsing)
- **Ruby** (using built-in JSON library)
- **PowerShell** (using `ConvertFrom-Json`)

Python was chosen for its readability and built-in JSON support without external dependencies.
