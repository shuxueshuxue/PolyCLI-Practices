#!/usr/bin/env python3
"""
Super simple file tree planner with A-B-A-B loop.
Planner creates tree -> Checker reviews -> repeat until perfect.
"""

from polycli import PolyAgent
from polycli.orchestration.session_registry import session_def, get_registry
import time
import os

# @@@ Session definition - this is what shows up in the control panel
@session_def(
    name="File Tree Planner",
    description="Create perfect file trees with A-B loop",
    params={"requirements": str, "max_attempts": int},
    category="Planning"
)
def plan_file_tree(requirements: str, max_attempts: int = 3):
    """
    Create a file tree with planner-checker loop.
    Keeps improving until checker approves.
    """
    
    # @@@ Pydantic models - define INSIDE function to avoid serialization issues
    from pydantic import BaseModel, Field
    from typing import List
    
    class FileTree(BaseModel):
        """What the planner outputs"""
        thinking: str = Field(description="Step-by-step reasoning about the design choices")
        project_name: str = Field(description="Name of the project")
        pattern: str = Field(description="Architecture pattern used")
        tech_stack: str = Field(description="Language and framework")
        tree_text: str = Field(description="The actual file tree as text")
        notes: str = Field(description="Brief explanation of decisions")

    class CheckResult(BaseModel):
        """What the checker outputs"""
        thinking: str = Field(description="Analysis reasoning for each checklist item")
        checklist: dict = Field(description="Checklist with item names as keys, PASS/FAIL as values")
        issues: List[str] = Field(description="List of problems found")
        fixes: List[str] = Field(description="What needs to be fixed")
        severity: str = Field(description="MINOR, MAJOR, or CRITICAL")
    
    # @@@ Load prompts - read the system prompts from files
    with open("file_tree_planner_prompt.md") as f:
        planner_prompt = f.read()
    
    with open("checker_prompt.md") as f:
        checker_prompt = f.read()
    
    # @@@ Setup - create agents with system prompts
    planner = PolyAgent(id="planner", system_prompt=planner_prompt)
    checker = PolyAgent(id="checker", system_prompt=checker_prompt)
    
    # @@@ A-B-A-B loop - keep going until checker says PASS
    current_tree = None
    check_result = None
    
    for attempt in range(max_attempts):
        print(f"\n--- Attempt {attempt + 1} ---")
        
        # @@@ A: Planner creates a tree
        if attempt == 0:
            # First try - just use the requirements
            plan_prompt = f"Create a file tree for: {requirements}"
        else:
            # Fix based on feedback
            plan_prompt = f"""
Previous tree had these issues:
{chr(10).join(check_result['issues'])}

Required fixes:
{chr(10).join(check_result['fixes'])}

Create an improved file tree for: {requirements}
"""
        
        # Run planner with structured output
        tree_result = planner.run(
            plan_prompt,
            schema_cls=FileTree,
            cli="no-tools",  # Use API mode for structured output
            tracked=True  # Track in session
        )
        
        if not tree_result.is_success:
            return {
                "status": "error",
                "message": f"Planner failed: {tree_result.error_message}"
            }
            
        current_tree = tree_result.data
        print(f"\nPlanner created: {current_tree['project_name']}")
        print(f"Pattern: {current_tree['pattern']}")
        print("\nTree:")
        print(current_tree['tree_text'])
        
        # @@@ B: Checker reviews the tree
        check_prompt = f"""
Review this file tree:

Project: {current_tree['project_name']}
Pattern: {current_tree['pattern']}
Tech: {current_tree['tech_stack']}

Tree:
{current_tree['tree_text']}

Notes: {current_tree['notes']}

Original requirements: {requirements}
"""
        
        # Run checker with structured output
        check_result_raw = checker.run(
            check_prompt,
            schema_cls=CheckResult,
            cli="no-tools",
            tracked=True  # Track in session
        )
        
        if not check_result_raw.is_success:
            return {
                "status": "error",
                "message": f"Checker failed: {check_result_raw.error_message}"
            }
            
        # @@@ Work with raw data, not Pydantic instance (for JSON serialization)
        check_result = check_result_raw.data
        
        # @@@ System decides verdict based on checklist
        # Check if value starts with "FAIL" (not exact match)
        failed_items = [k for k, v in check_result['checklist'].items() if v.startswith("FAIL")]
        verdict = "PASS" if len(failed_items) == 0 else "FAIL"
        
        print(f"\nChecklist results: {len(check_result['checklist'])} items")
        print(f"Failed items: {len(failed_items)}")
        print(f"System verdict: {verdict}")
        print(f"Severity: {check_result['severity']}")
        
        # @@@ Check if we're done
        if verdict == "PASS":
            print("\n✅ File tree approved!")
            return {
                "status": "success",
                "attempts": attempt + 1,
                "tree": current_tree,
                "final_verdict": "APPROVED",
                "checklist": check_result['checklist']
            }
        else:
            print(f"Issues found: {len(check_result['issues'])}")
            for issue in check_result['issues']:
                print(f"  - {issue}")
    
    # @@@ Max attempts reached
    return {
        "status": "partial",
        "attempts": max_attempts,
        "tree": current_tree,
        "final_verdict": "NOT_APPROVED",
        "remaining_issues": check_result['issues'] if check_result else [],
        "failed_checks": failed_items if check_result else []
    }

def main():
    """Launch the control panel"""
    # @@@ Enable cache - makes testing much faster
    os.environ['POLYCLI_CACHE'] = 'true'
    print("💾 Cache enabled for faster iteration")
    
    # @@@ Get registry - sessions auto-register via decorator
    registry = get_registry()
    
    # @@@ Start web control panel
    print("🚀 Starting File Tree Planner Control Panel...")
    registry.serve_control_panel(port=8765)
    print("\n📊 Control panel at http://localhost:8765")
    print("Press Ctrl+C to stop\n")
    
    # @@@ Keep running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")

if __name__ == "__main__":
    main()