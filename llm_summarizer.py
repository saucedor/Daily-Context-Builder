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
        commits_data: List[Dict],
        calendar_events: List[Dict],
        verbose: bool = False
    ) -> str:
        """
        Generate a standup-ready summary using Claude.
        
        Args:
            commits_data: List of commit dictionaries from GitHub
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
        commits_data: List[Dict],
        calendar_events: List[Dict]
    ) -> str:
        """
        Build formatted context from commits and calendar data.
        
        Args:
            commits_data: List of commit dictionaries
            calendar_events: List of event dictionaries
            
        Returns:
            Formatted context string
        """
        context = "# CONTEXT DATA\n\n"
        
        # Add commits information
        context += "## Recent Commits (Last 24 Hours)\n\n"
        if commits_data:
            for commit in commits_data:
                context += f"- **[{commit['repo_name']}]** {commit['commit_message']}\n"
                context += f"  - Time: {commit['timestamp']}\n"
                context += f"  - Files changed: {commit['files_changed']}\n"
                context += f"  - Changes: +{commit['additions']}/-{commit['deletions']}\n"
                
                # Add file details if available
                if commit.get('files_list') and len(commit['files_list']) > 0:
                    context += f"  - Files modified:\n"
                    for file_info in commit['files_list'][:10]:  # Limit to first 10 files
                        status_emoji = {'added': '➕', 'modified': '✏️', 'removed': '➖'}.get(file_info['status'], '📝')
                        context += f"    {status_emoji} {file_info['filename']} (+{file_info['additions']}/-{file_info['deletions']})\n"
                    if len(commit['files_list']) > 10:
                        context += f"    ... and {len(commit['files_list']) - 10} more files\n"
                
                # Add full commit message if different from summary
                if commit.get('full_message') and commit['full_message'] != commit['commit_message']:
                    context += f"  - Full description: {commit['full_message']}\n"
                context += "\n"
        else:
            context += "No commits in the last 24 hours.\n\n"
        
        # Add calendar information
        context += "## Today's Schedule\n\n"
        if calendar_events:
            for event in calendar_events:
                context += f"- **{event['start_time']}-{event['end_time']}**: {event['summary']}\n"
                if event['attendees'] > 0:
                    context += f"  - Attendees: {event['attendees']}\n"
                if event['location']:
                    context += f"  - Location: {event['location']}\n"
                if event['description']:
                    context += f"  - Description: {event['description']}\n"
                context += f"  - Duration: {event['duration_minutes']} minutes\n\n"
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
        prompt = f"""You are an AI assistant helping prepare a concise standup meeting update. Based on the developer's recent activity, create a professional 1-minute standup summary.

{context}

IMPORTANT INSTRUCTIONS:
- Use the SPECIFIC commit messages, file names, and details provided above - don't be generic
- Quote the actual work done based on commit messages (e.g., if commit says "Fix auth bug", say "I fixed an authentication bug")
- Mention the specific repositories AND files worked on by name
- Reference the actual files changed (e.g., "I modified config.py and main.py")
- Reference the actual number of files changed and lines added/deleted when relevant
- DO NOT make up vague descriptions - be specific to what the commits actually say

Please generate a standup update with these sections:

**Yesterday/Recent Work**: 
- What did I accomplish based on the commits above? 
- Be SPECIFIC - mention actual features, bugs, or changes from commit messages
- Include repository names and what was done in each

**Today's Plan**: 
- Based on recent work trajectory and calendar events, what am I working on today?
- Continue work mentioned in commits or attend scheduled meetings

**Blockers**: 
- Any obstacles? (state "None" if nothing is evident from the data)

Guidelines:
- Keep it concise (1 minute when spoken)
- Use first person ("I worked on...", "I fixed...", "I implemented...")
- Be SPECIFIC to the actual commits - don't generalize
- If only one commit, focus deeply on what that specific commit accomplished

Format the response in clear sections with bullet points."""

        return prompt
    
    def generate_quick_summary(
        self,
        commits_data: List[Dict],
        calendar_events: List[Dict]
    ) -> str:
        """
        Generate a quick text-based summary without using AI (fallback option).
        
        Args:
            commits_data: List of commit dictionaries
            calendar_events: List of event dictionaries
            
        Returns:
            Simple formatted summary
        """
        summary = "📊 DAILY STANDUP SUMMARY\n"
        summary += "=" * 50 + "\n\n"
        
        # Yesterday's work
        summary += "✅ YESTERDAY/RECENT WORK:\n"
        if commits_data:
            repos_touched = set(c['repo_name'] for c in commits_data)
            summary += f"   • Made {len(commits_data)} commit(s) across {len(repos_touched)} repo(s)\n"
            for repo in sorted(repos_touched):
                repo_commits = [c for c in commits_data if c['repo_name'] == repo]
                summary += f"   • {repo}: {len(repo_commits)} commit(s)\n"
                for commit in repo_commits[:3]:  # Show max 3 per repo
                    summary += f"     - {commit['commit_message']}\n"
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
        summary += "   • None reported\n"
        
        return summary


def main():
    """Test function for standalone execution."""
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
