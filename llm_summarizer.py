"""
LLM Summarizer Module
Uses Anthropic Claude API to generate standup summaries from commits and calendar data.
"""

from typing import List, Dict
import anthropic
from anthropic import Anthropic, APIError

from config import Config


class LLMSummarizer:
    """Handles AI-powered summarization using Claude API."""
    
    def __init__(self):
        """Initialize Anthropic client."""
        self.client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)
        self.model = Config.CLAUDE_MODEL
        self.max_tokens = Config.CLAUDE_MAX_TOKENS
    
    def generate_standup_summary(
        self,
        commits_data: Dict,
        calendar_events: List[Dict],
        verbose: bool = False
    ) -> str:
        """
        Generate a standup-ready summary using Claude.
        
        Args:
            commits_data: Dictionary of repository data with commits (grouped)
            calendar_events: List of event dictionaries from Google Calendar
            verbose: If True, print the context sent to Claude
            
        Returns:
            Formatted standup summary string
            
        Raises:
            APIError: If Claude API request fails
        """
        # Build context for Claude
        context = self._build_context(commits_data, calendar_events)
        
        # Create the prompt
        prompt = self._create_standup_prompt(context)
        
        if verbose:
            print("📋 DEBUG: Context being sent to Claude:\n")
            print("=" * 70)
            print(context)
            print("=" * 70 + "\n")
        
        try:
            print("🤖 Generating standup summary with Claude AI...\n")
            
            # Call Claude API
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            # Extract the response
            summary = message.content[0].text
            
            print("✓ Summary generated successfully\n")
            return summary
            
        except APIError as e:
            raise Exception(f"❌ Claude API error: {e}") from e
        except Exception as e:
            raise Exception(f"❌ Error generating summary: {e}") from e
    
    def _build_context(
        self,
        commits_data: Dict,
        calendar_events: List[Dict]
    ) -> str:
        """
        Build formatted context from commits and calendar data.
        
        Args:
            commits_data: Dictionary of repository data with commits
            calendar_events: List of event dictionaries
            
        Returns:
            Formatted context string
        """
        context = "# DEVELOPER ACTIVITY DATA\n\n"
        
        # Add commits information - grouped by repository
        context += "## Git Commits (Last 24 Hours)\n\n"
        if commits_data:
            for repo_name, repo_info in commits_data.items():
                context += f"### Repository: {repo_name}\n"
                context += f"- Branch: {repo_info['branch']}\n"
                context += f"- Total commits: {repo_info['total_commits']}\n"
                
                # Add flags if present
                flags = []
                if repo_info['has_wip']:
                    flags.append("Contains WIP commits")
                if repo_info['has_todo']:
                    flags.append("Has TODO/FIXME notes")
                if flags:
                    context += f"- Flags: {', '.join(flags)}\n"
                
                context += "\nCommits:\n"
                for commit in repo_info['commits']:
                    context += f"- {commit['commit_message']}\n"
                    
                    # Add key files if available
                    if commit.get('files_list') and len(commit['files_list']) > 0:
                        key_files = [f['filename'] for f in commit['files_list'][:3]]
                        context += f"  Key files: {', '.join(key_files)}\n"
                    
                    # Add full message if it has more detail
                    if commit.get('full_message') and commit['full_message'] != commit['commit_message']:
                        # Only include if it's not too long
                        if len(commit['full_message']) < 200:
                            context += f"  Details: {commit['full_message'].strip()}\n"
                
                context += "\n"
        else:
            context += "No commits in the last 24 hours.\n\n"
        
        # Add calendar information
        context += "## Today's Calendar\n\n"
        if calendar_events:
            for event in calendar_events:
                context += f"- {event['start_time']}-{event['end_time']}: {event['summary']}\n"
                if event.get('description'):
                    # Try to extract project context from description
                    desc = event['description'][:150]  # Limit length
                    context += f"  Context: {desc}\n"
                if event['location']:
                    context += f"  Location: {event['location']}\n"
                context += "\n"
        else:
            context += "No events scheduled for today.\n\n"
        
        return context
    
    def _create_standup_prompt(self, context: str) -> str:
        """
        Create the prompt for Claude to generate standup summary.
        
        Args:
            context: Formatted context data
            
        Returns:
            Complete prompt string
        """
        prompt = f"""You're helping a developer prepare their daily standup. Create a natural, conversational summary that sounds like a human wrote it - not a robot.

{context}

CRITICAL RULES:
1. Write like a REAL PERSON preparing for standup - casual, direct, natural
2. Group commits by repository/project - if multiple commits in same repo, summarize the overall work
3. Focus on WHAT feature/task was done, NOT implementation details
4. DO NOT mention: line counts, number of files, technical metrics
5. DO mention: specific feature names, bug fixes, project names
6. Branch names: ONLY mention if it's NOT main/master (means it's WIP)
7. If you see multiple small commits in same repo: say "made several commits on [feature]" not list each one
8. WIP/TODO flags: consider mentioning as potential blockers if relevant
9. Maximum 3-4 bullets per section - be selective!

OUTPUT FORMAT (use bullet points only):

**Yesterday/Recent Work:**
• [Project/Repo]: [What specific feature/task - be natural and concise]
• [Another project if applicable]

**Today:**
• [Meeting from calendar - include project context if in description]
• [Planned work based on yesterday's commits]

**Blockers:**
• [Mention WIP/TODO items if they seem blocking]
• Or just: None

GOOD EXAMPLES:
• Daily-Context-Builder: Built the GitHub and Calendar integrations, now auto-generating standup summaries
• Personal-Website (feature/redesign): Redesigned nav component - still WIP, need to finish mobile view
• Sprint Planning for GE Aerospace project (2pm)
• Paystand technical interview demo (5:30pm)

BAD EXAMPLES (don't do this):
• Made commits to Daily-Context-Builder repository with 267 lines added
• Worked on various files in the codebase
• Continued development activities
• Modified calendar_integration.py, github_integration.py, and llm_summarizer.py

Keep it natural, specific, and useful for an actual standup meeting."""

        return prompt
    
    def generate_quick_summary(
        self,
        commits_data: Dict,
        calendar_events: List[Dict]
    ) -> str:
        """
        Generate a quick text-based summary without using AI (fallback option).
        
        Args:
            commits_data: Dictionary of repository data with commits
            calendar_events: List of event dictionaries
            
        Returns:
            Simple formatted summary
        """
        summary = "📊 DAILY STANDUP SUMMARY\n"
        summary += "=" * 50 + "\n\n"
        
        # Yesterday's work
        summary += "✅ YESTERDAY/RECENT WORK:\n"
        if commits_data:
            total_commits = sum(data['total_commits'] for data in commits_data.values())
            summary += f"   • Made {total_commits} commit(s) across {len(commits_data)} repo(s)\n"
            for repo_name, repo_info in commits_data.items():
                branch_info = f" ({repo_info['branch']})" if repo_info['branch'] not in ['main', 'master'] else ""
                summary += f"   • {repo_name}{branch_info}: {repo_info['total_commits']} commit(s)\n"
                for commit in repo_info['commits'][:3]:  # Show max 3 per repo
                    summary += f"     - {commit['commit_message']}\n"
                if repo_info['has_wip']:
                    summary += f"     ⚠️ Contains WIP commits\n"
        else:
            summary += "   • No commits in the last 24 hours\n"
        
        summary += "\n"
        
        # Today's plan
        summary += "📅 TODAY'S PLAN:\n"
        if calendar_events:
            summary += f"   • {len(calendar_events)} meeting(s) scheduled\n"
            for event in calendar_events:
                summary += f"   • {event['start_time']}: {event['summary']} ({event['duration_minutes']}min)\n"
        else:
            summary += "   • No meetings scheduled - focus time!\n"
        
        summary += "\n"
        
        # Blockers
        summary += "🚧 BLOCKERS:\n"
        blockers_found = False
        if commits_data:
            for repo_name, repo_info in commits_data.items():
                if repo_info['has_todo']:
                    summary += f"   • {repo_name}: Has TODO/FIXME items to address\n"
                    blockers_found = True
        
        if not blockers_found:
            summary += "   • None\n"
        
        return summary


def main():
    print("🚀 Testing LLM Summarizer...\n")
    
    # Mock data for testing
    mock_commits = [
        {
            'repo_name': 'user/project-a',
            'commit_message': 'Fix authentication bug in login flow',
            'full_message': 'Fix authentication bug in login flow\n\nAdded proper error handling for OAuth tokens.',
            'timestamp': '2025-12-17 10:30:00 UTC',
            'files_changed': 3,
            'additions': 45,
            'deletions': 12,
            'sha': 'abc1234',
            'url': 'https://github.com/user/project-a/commit/abc1234'
        },
        {
            'repo_name': 'user/project-b',
            'commit_message': 'Update documentation for API endpoints',
            'full_message': 'Update documentation for API endpoints',
            'timestamp': '2025-12-17 14:15:00 UTC',
            'files_changed': 2,
            'additions': 78,
            'deletions': 5,
            'sha': 'def5678',
            'url': 'https://github.com/user/project-b/commit/def5678'
        }
    ]
    
    mock_events = [
        {
            'summary': 'Daily Standup',
            'start_time': '09:00',
            'end_time': '09:15',
            'duration_minutes': 15,
            'attendees': 5,
            'location': 'Zoom',
            'description': 'Daily team sync',
            'status': 'confirmed'
        },
        {
            'summary': 'Code Review Session',
            'start_time': '15:00',
            'end_time': '16:00',
            'duration_minutes': 60,
            'attendees': 3,
            'location': 'Google Meet',
            'description': 'Review PRs from the team',
            'status': 'confirmed'
        }
    ]
    
    try:
        summarizer = LLMSummarizer()
        
        # Generate AI summary
        summary = summarizer.generate_standup_summary(mock_commits, mock_events)
        print("=" * 60)
        print(summary)
        print("=" * 60)
        
        # Also show quick summary
        print("\n\n🔄 Alternative: Quick Summary (no AI)\n")
        quick_summary = summarizer.generate_quick_summary(mock_commits, mock_events)
        print(quick_summary)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
