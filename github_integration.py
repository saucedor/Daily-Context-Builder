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
        
    def get_recent_commits(self, hours: int = 24) -> Dict:
        """
        Fetch commits from the last N hours across all user repositories.
        Returns commits grouped by repository with intelligent analysis.
        
        Args:
            hours: Number of hours to look back (default: 24)
            
        Returns:
            Dictionary grouped by repository:
            {
                "repo_name": {
                    "commits": [list of commit dicts],
                    "branch": "most common branch",
                    "total_commits": count,
                    "has_wip": bool,
                    "has_todo": bool
                }
            }
            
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
        repos_data = {}  # Changed to dict for grouping
        
        print(f"🔍 Searching commits since {since_time.strftime('%Y-%m-%d %H:%M:%S UTC')}...")
        
        try:
            # Strategy: Search ALL events for the user, then extract repos from there
            # This catches contributions to any repo, not just owned repos
            
            # Get user's recent events (includes pushes to any repo)
            events = user.get_events()
            repos_to_check = set()
            
            # Collect unique repos from push events
            for event in events:
                if event.type == "PushEvent":
                    try:
                        repo_name = event.repo.name
                        repos_to_check.add(repo_name)
                    except:
                        continue
                # Limit to recent events (last 100)
                if len(repos_to_check) > 50:  # Reasonable limit
                    break
            
            print(f"🔍 Found {len(repos_to_check)} repositories with recent activity")
            
            # Also add user's own repos
            user_repos = user.get_repos(sort='pushed', direction='desc')
            for repo in user_repos:
                if not repo.archived:
                    repos_to_check.add(repo.full_name)
            
            print(f"🔍 Checking {len(repos_to_check)} total repositories...")
            
            repo_count = 0
            
            # Now check each repo for commits
            for repo_full_name in repos_to_check:
                try:
                    repo = self.github.get_repo(repo_full_name)
                    
                    # Skip archived repositories
                    if repo.archived:
                        continue
                        
                    repo_count += 1
                    
                    # Get commits from this repository
                    commits = repo.get_commits(author=user, since=since_time)
                    
                    repo_commits = []
                    branches_seen = []
                    has_wip = False
                    has_todo = False
                    
                    for commit in commits:
                        commit_date = commit.commit.author.date
                        
                        # Double-check the time filter (API might be inclusive)
                        if commit_date < since_time:
                            continue
                        
                        # Get branch info
                        branch_name = "unknown"
                        try:
                            branches = repo.get_branches()
                            for branch in branches:
                                if branch.commit.sha == commit.sha:
                                    branch_name = branch.name
                                    break
                            # If not found, try to get from first branch that contains this commit
                            if branch_name == "unknown":
                                for branch in branches:
                                    try:
                                        if repo.compare(branch.commit.sha, commit.sha).ahead_by >= 0:
                                            branch_name = branch.name
                                            break
                                    except:
                                        continue
                        except:
                            # If we can't determine branch, use default
                            try:
                                branch_name = repo.default_branch
                            except:
                                branch_name = "main"
                        
                        branches_seen.append(branch_name)
                        
                        # Get commit details
                        files_count = commit.stats.total if hasattr(commit.stats, 'total') else 0
                        
                        # Get list of files changed (top 5 most relevant)
                        files_list = []
                        try:
                            for file in commit.files:
                                files_list.append({
                                    'filename': file.filename,
                                    'status': file.status,
                                    'additions': file.additions,
                                    'deletions': file.deletions
                                })
                        except:
                            pass
                        
                        # Sort by total changes and take top 5
                        files_list.sort(key=lambda f: f['additions'] + f['deletions'], reverse=True)
                        files_list = files_list[:5]
                        
                        # Detect WIP/TODO patterns
                        commit_message_full = commit.commit.message.upper()
                        if 'WIP' in commit_message_full or 'WORK IN PROGRESS' in commit_message_full:
                            has_wip = True
                        if 'TODO' in commit_message_full or 'FIXME' in commit_message_full:
                            has_todo = True
                        
                        commit_info = {
                            'repo_name': repo.full_name,
                            'commit_message': commit.commit.message.split('\n')[0],  # First line only
                            'full_message': commit.commit.message,
                            'timestamp': commit_date.strftime('%Y-%m-%d %H:%M:%S UTC'),
                            'files_changed': files_count,
                            'files_list': files_list,
                            'additions': commit.stats.additions,
                            'deletions': commit.stats.deletions,
                            'sha': commit.sha[:7],
                            'url': commit.html_url,
                            'branch': branch_name
                        }
                        
                        repo_commits.append(commit_info)
                    
                    # If we found commits for this repo, add to grouped data
                    if repo_commits:
                        # Determine most common branch
                        most_common_branch = max(set(branches_seen), key=branches_seen.count) if branches_seen else "main"
                        
                        repos_data[repo.full_name] = {
                            'commits': repo_commits,
                            'branch': most_common_branch,
                            'total_commits': len(repo_commits),
                            'has_wip': has_wip,
                            'has_todo': has_todo
                        }
                        
                except GithubException as e:
                    # Skip repositories we can't access (e.g., empty repos, permission issues)
                    if e.status == 409:  # Empty repository
                        continue
                    if e.status == 404:  # Repo not found or no access
                        continue
                    print(f"⚠️  Warning: Could not access commits from {repo_full_name}: {e.data.get('message', str(e))}")
                    continue
                except Exception as e:
                    # Catch any other errors and continue
                    print(f"⚠️  Warning: Error processing {repo_full_name}: {str(e)}")
                    continue
            
            total_commits = sum(repo_data['total_commits'] for repo_data in repos_data.values())
            print(f"✓ Scanned {repo_count} repositories")
            print(f"✓ Found {total_commits} commits across {len(repos_data)} repositories\n")
            
            return repos_data
            
        except Exception as e:
            raise Exception(f"❌ Error fetching commits: {str(e)}") from e
    
    def format_commits_summary(self, repos_data: Dict) -> str:
        """
        Format commits into a human-readable summary grouped by repository.
        
        Args:
            repos_data: Dictionary of repository data with commits
            
        Returns:
            Formatted string summary of commits
        """
        if not repos_data:
            return "No commits found in the specified time period."
        
        total_commits = sum(data['total_commits'] for data in repos_data.values())
        summary = f"📊 Summary: {total_commits} commit(s) across {len(repos_data)} repository(ies)\n\n"
        
        for repo_name, repo_info in repos_data.items():
            summary += f"📦 {repo_name} ({repo_info['branch']})\n"
            summary += f"   {repo_info['total_commits']} commit(s)"
            if repo_info['has_wip']:
                summary += " ⚠️ WIP"
            if repo_info['has_todo']:
                summary += " 📝 TODO"
            summary += "\n\n"
            
            for commit in repo_info['commits']:
                summary += f"  • {commit['commit_message']}\n"
                summary += f"    {commit['timestamp']} | "
                summary += f"+{commit['additions']}/-{commit['deletions']} | {commit['sha']}\n"
                
                # Show top files
                if commit.get('files_list') and len(commit['files_list']) > 0:
                    file_names = [f['filename'] for f in commit['files_list'][:3]]
                    summary += f"    Files: {', '.join(file_names)}"
                    if commit['files_changed'] > 3:
                        summary += f" ... +{commit['files_changed'] - 3} more"
                    summary += "\n"
                
                summary += f"    {commit['url']}\n\n"
        
        return summary


def main():
    """Test function for standalone execution."""
    print("🚀 Testing GitHub Integration...\n")
    
    try:
        github_client = GitHubIntegration()
        repos_data = github_client.get_recent_commits(hours=24)
        
        if repos_data:
            print(github_client.format_commits_summary(repos_data))
        else:
            print("✓ No commits found in the last 24 hours.")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
