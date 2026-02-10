#!/usr/bin/env python3
"""
Terraform Plan Validator Script

This script validates a terraform plan JSON file to ensure:
1. Only 'create' or 'modify' actions are present
2. 'modify' actions only change the 'tags' attribute
3. Within 'tags', only the 'GitCommitHash' tag is modified
4. No 'delete' or other destructive actions are present
"""

import json
import sys
from typing import Dict, List, Any


def validate_terraform_plan(plan_data: Dict[str, Any]) -> tuple[bool, List[str]]:
    """
    Validate the terraform plan against the specified rules.
    
    Returns:
        tuple: (is_valid: bool, errors: List[str])
    """
    errors = []
    
    # Check if resource_changes exists
    if 'resource_changes' not in plan_data:
        errors.append("ERROR: No 'resource_changes' found in plan file")
        return False, errors
    
    resource_changes = plan_data['resource_changes']
    
    if not resource_changes:
        # Empty plan is valid
        return True, []
    
    for idx, resource in enumerate(resource_changes):
        resource_address = resource.get('address', f'resource_{idx}')
        change = resource.get('change', {})
        actions = change.get('actions', [])
        
        # Check for invalid actions
        for action in actions:
            if action not in ['create', 'modify', 'no-op']:
                errors.append(
                    f"ERROR: Resource '{resource_address}' has forbidden action: '{action}'"
                )
                errors.append(f"ACTION REQUIRED: Plan contains '{action}' operation which is not allowed. Plan must not proceed.")
                return False, errors
        
        # If it's a modify action, validate what's being modified
        if 'modify' in actions or 'update' in actions:
            before = change.get('before', {})
            after = change.get('after', {})
            
            # Get the list of attributes being modified
            modified_attrs = get_modified_attributes(before, after)
            
            # Check if only 'tags' is being modified
            if len(modified_attrs) > 1 or (len(modified_attrs) == 1 and 'tags' not in modified_attrs):
                errors.append(
                    f"ERROR: Resource '{resource_address}' is modifying attributes other than 'tags': {modified_attrs}"
                )
                errors.append(
                    f"ACTION REQUIRED: Only 'tags' attribute modifications are allowed. Plan must not proceed."
                )
                return False, errors
            
            # If tags are being modified, check if only GitCommitHash is changed
            if 'tags' in modified_attrs:
                before_tags = before.get('tags', {})
                after_tags = after.get('tags', {})
                
                if before_tags is None:
                    before_tags = {}
                if after_tags is None:
                    after_tags = {}
                
                # Find which tags are being modified
                modified_tags = []
                all_tag_keys = set(list(before_tags.keys()) + list(after_tags.keys()))
                
                for tag_key in all_tag_keys:
                    before_value = before_tags.get(tag_key)
                    after_value = after_tags.get(tag_key)
                    
                    if before_value != after_value:
                        modified_tags.append(tag_key)
                
                # Check if only GitCommitHash is modified
                if len(modified_tags) != 1 or modified_tags[0] != 'GitCommitHash':
                    errors.append(
                        f"ERROR: Resource '{resource_address}' is modifying tags other than 'GitCommitHash': {modified_tags}"
                    )
                    errors.append(
                        f"ACTION REQUIRED: Only 'GitCommitHash' tag modifications are allowed. Plan must not proceed."
                    )
                    return False, errors
    
    return True, errors


def get_modified_attributes(before: Dict, after: Dict) -> List[str]:
    """
    Compare before and after states to find modified attributes.
    
    Returns:
        List of attribute names that have been modified
    """
    if before is None:
        before = {}
    if after is None:
        after = {}
    
    modified = []
    all_keys = set(list(before.keys()) + list(after.keys()))
    
    for key in all_keys:
        # Skip None/computed values in certain cases
        before_value = before.get(key)
        after_value = after.get(key)
        
        if before_value != after_value:
            modified.append(key)
    
    return modified


def main():
    """Main execution function."""
    if len(sys.argv) != 2:
        print("Usage: python script.py <tfplan.json>")
        print("\nExample: python script.py tfplan.json")
        sys.exit(1)
    
    plan_file = sys.argv[1]
    
    try:
        with open(plan_file, 'r') as f:
            plan_data = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: File '{plan_file}' not found")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in file '{plan_file}': {e}")
        sys.exit(1)
    
    is_valid, errors = validate_terraform_plan(plan_data)
    
    if is_valid:
        print("✓ PLAN VALIDATION PASSED")
        print("The terraform plan is valid and can proceed with apply.")
        sys.exit(0)
    else:
        print("✗ PLAN VALIDATION FAILED")
        print("\nValidation Errors:")
        for error in errors:
            print(f"  {error}")
        print("\nThe terraform plan must NOT proceed with apply.")
        sys.exit(1)


if __name__ == "__main__":
    main()
