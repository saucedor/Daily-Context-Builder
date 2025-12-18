"""
GitHub Integration Module
Fetches recent commits from user's repositories using PyGithub.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional
from github import Github, GithubException, UnknownObjectException
import pytz

from config import Config


class GitHubIntegration:
    """Handles GitHub API interactions to fetch commit data."""
    
    def __init__(self):
        """Initialize GitHub client with authentication token."""
        self.github = Github(Config.GITHUB_TOKEN)
        self.username = Config.GITHUB_USERNAME
        
    def get_recent_commits(self, hours: int = 24) -> List[Dict]:
        """
        Fetch commits from the last N hours across all user repositories.
        
        Args:
            hours: Number of hours to look back (default: 24)
            
        Returns:
            List of dictionaries containing commit information:
            - repo_name: Name of the repository
            - commit_message: Commit message
            - timestamp: When the commit was made
            - files_changed: Number of files changed
            - sha: Commit SHA
            - url: GitHub URL to the commit
            
        Raises:
            GithubException: If authentication fails or API error occurs
        """
        try:
            # Verify authentication
            user = self.github.get_user(self.username)
            print(f"✓ Authenticated as: {user.login}")
            
        except GithubException as e:
            if e.status == 401:
                raise Exception("❌ GitHub authentication failed. Check your GITHUB_TOKEN.") from e
            elif e.status == 404:
                raise Exception(f"❌ User '{self.username}' not found. Check your GITHUB_USERNAME.") from e
            else:
                raise Exception(f"❌ GitHub API error: {e.data.get('message', str(e))}") from e
        
        # Calculate time threshold
        since_time = datetime.now(pytz.UTC) - timedelta(hours=hours)
        commits_data = []
        
        print(f"🔍 Searching commits since {since_time.strftime('%Y-%m-%d %H:%M:%S UTC')}...")
        
        try:
            # Get all repositories for the user
            repos = user.get_repos(sort='pushed', direction='desc')
            repo_count = 0
            
            for repo in repos:
                # Skip archived repositories
                if repo.archived:
                    continue
                    
                repo_count += 1
                
                try:
                    # Get commits from this repository
                    commits = repo.get_commits(author=user, since=since_time)
                    
                    for commit in commits:
                        commit_date = commit.commit.author.date
                        
                        # Double-check the time filter (API might be inclusive)
                        if commit_date < since_time:
                            continue
                        
                        # Get commit details
                        # Note: commit.files is a list in PyGithub 2.3+, stats has total files
                        files_count = commit.stats.total if hasattr(commit.stats, 'total') else 0
                        
                        # Get list of files changed
                        files_list = []
                        try:
                            for file in commit.files:
                                files_list.append({
                                    'filename': file.filename,
                                    'status': file.status,  # added, modified, removed
                                    'additions': file.additions,
                                    'deletions': file.deletions
                                })
                        except:
                            pass  # If we can't get file details, continue without them
                        
                        commit_info = {
                            'repo_name': repo.full_name,
                            'commit_message': commit.commit.message.split('\n')[0],  # First line only
                            'full_message': commit.commit.message,
                            'timestamp': commit_date.strftime('%Y-%m-%d %H:%M:%S UTC'),
                            'files_changed': files_count,
                            'files_list': files_list,  # New: detailed file list
                            'additions': commit.stats.additions,
                            'deletions': commit.stats.deletions,
                            'sha': commit.sha[:7],  # Short SHA
                            'url': commit.html_url
                        }
                        
                        commits_data.append(commit_info)
                        
                except GithubException as e:
                    # Skip repositories we can't access (e.g., empty repos)
                    if e.status == 409:  # Empty repository
                        continue
                    print(f"⚠️  Warning: Could not access commits from {repo.full_name}: {e.data.get('message', str(e))}")
                    continue
            
            print(f"✓ Scanned {repo_count} repositories")
            print(f"✓ Found {len(commits_data)} commits in the last {hours} hours\n")
            
            # Sort by timestamp (most recent first)
            commits_data.sort(key=lambda x: x['timestamp'], reverse=True)
            
            return commits_data
            
        except Exception as e:
            raise Exception(f"❌ Error fetching commits: {str(e)}") from e
    
    def format_commits_summary(self, commits: List[Dict]) -> str:
        """
        Format commits into a human-readable summary.
        
        Args:
            commits: List of commit dictionaries
            
        Returns:
            Formatted string summary of commits
        """
        if not commits:
            return "No commits found in the specified time period."
        
        summary = f"📊 Summary: {len(commits)} commit(s) found\n\n"
        
        for commit in commits:
            summary += f"• [{commit['repo_name']}] {commit['commit_message']}\n"
            summary += f"  {commit['timestamp']} | {commit['files_changed']} files | "
            summary += f"+{commit['additions']}/-{commit['deletions']} | {commit['sha']}\n"
            
            # Add file details if available
            if commit.get('files_list') and len(commit['files_list']) > 0:
                summary += f"  Files: "
                file_names = [f['filename'] for f in commit['files_list'][:5]]
                summary += ", ".join(file_names)
                if len(commit['files_list']) > 5:
                    summary += f" ... and {len(commit['files_list']) - 5} more"
                summary += "\n"
            
            summary += f"  {commit['url']}\n\n"
        
        return summary


def main():
    """Test function for standalone execution."""
    print("🚀 Testing GitHub Integration...\n")
    
    try:
        github_client = GitHubIntegration()
        commits = github_client.get_recent_commits(hours=24)
        
        if commits:
            print(github_client.format_commits_summary(commits))
        else:
            print("✓ No commits found in the last 24 hours.")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
