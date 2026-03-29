import os
import sqlite3
import subprocess
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

# Initialize FastMCP Server
mcp = FastMCP("Praxis MCP Server")

# Tool 1: Autonomous SQL database querying
@mcp.tool()
def query_database(query: str, db_path: str = "praxis_memory.db") -> str:
    """Execute autonomous SQL queries against the local Praxis SQLite database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        # Note: robust checking would parse AST, this is simple matching
        if query.strip().upper().startswith(("INSERT", "UPDATE", "DELETE", "CREATE", "DROP", "ALTER")):
            conn.commit()
            return f"Executed write query successfully: {cursor.rowcount} rows affected."
        else:
            rows = cursor.fetchall()
            return f"Query returned {len(rows)} rows: {rows}"
    except Exception as e:
        return f"SQL execution error: {str(e)}"
    finally:
        if 'conn' in locals():
            conn.close()

# Tool 2: Pushing validated code commits to GitHub repositories
class GitCommitArgs(BaseModel):
    repo_path: str = Field(description="Local path to the git repository")
    commit_message: str = Field(description="Commit message")
    branch: str = Field(default="main", description="Branch to push to")

@mcp.tool()
def push_validated_commits(args: GitCommitArgs) -> str:
    """Commit all changes and push to a remote GitHub repository."""
    repo = args.repo_path
    try:
        subprocess.run(["git", "status"], check=True, cwd=repo, capture_output=True)
        subprocess.run(["git", "add", "."], check=True, cwd=repo, capture_output=True)
        subprocess.run(["git", "commit", "-m", args.commit_message], check=True, cwd=repo, capture_output=True)
        result = subprocess.run(["git", "push", "origin", args.branch], check=True, cwd=repo, capture_output=True, text=True)
        return f"Successfully pushed commits to {args.branch}.\n{result.stdout}"
    except subprocess.CalledProcessError as e:
        return f"Git operation failed: {e.stderr}"
    except Exception as e:
        return f"Unexpected error during git push: {str(e)}"

# Tool 3: Executing secure internal operational scripts
@mcp.tool()
def execute_operational_script(script_path: str, args: list[str] = None) -> str:
    """Execute secure internal operational scripts within authorized directories."""
    # Security constraint: only allow scripts in /Users/vasu/Desktop/Praxis/scripts directory
    AUTHORIZED_DIR = "/Users/vasu/Desktop/Praxis/scripts"
    
    if not os.path.abspath(script_path).startswith(AUTHORIZED_DIR):
        return f"Security Error: Execution restricted to {AUTHORIZED_DIR}"
        
    if not os.path.exists(script_path):
        return f"Script not found: {script_path}"
        
    cmd = [script_path]
    if args:
        cmd.extend(args)
        
    try:
        if script_path.endswith('.py'):
            cmd.insert(0, 'python3')
        elif str(os.access(script_path, os.X_OK)) == "False" and script_path.endswith('.sh'):
            cmd.insert(0, 'bash')
            
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        return f"Script executed successfully.\nOutputs:\n{result.stdout}"
    except subprocess.CalledProcessError as e:
        return f"Script failed with exit code {e.returncode}.\nOutputs:\n{e.stderr}"
    except Exception as e:
        return f"Failed to execute script: {str(e)}"

if __name__ == "__main__":
    mcp.run()
