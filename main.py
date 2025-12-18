"""
Daily Context Builder - Main CLI Entry Point
Orchestrates GitHub commits, calendar events, and AI summarization for standup meetings.
"""

import argparse
import sys
from datetime import datetime

from config import Config
from github_integration import GitHubIntegration
from calendar_integration import CalendarIntegration
from llm_summarizer import LLMSummarizer


def print_banner():
    """Print application banner."""
    print("\n" + "=" * 70)
    print("  📋 DAILY CONTEXT BUILDER - AI Standup Assistant")
    print("=" * 70 + "\n")


def print_section(title: str):
    """Print a section header."""
    print(f"\n{'─' * 70}")
    print(f"  {title}")
    print('─' * 70 + "\n")


def main():
    """Main CLI entry point."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Daily Context Builder - Generate AI-powered standup summaries',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    # Generate summary for last 24 hours
  python main.py --hours 48         # Generate summary for last 48 hours
  python main.py --no-ai            # Skip AI summary, show raw data only
  python main.py --config           # Show current configuration
  python main.py --test-github      # Test GitHub integration only
  python main.py --test-calendar    # Test Calendar integration only

For setup instructions, see README.md
        """
    )
    
    parser.add_argument(
        '--hours',
        type=int,
        default=Config.DEFAULT_HOURS_LOOKBACK,
        help=f'Number of hours to look back for commits (default: {Config.DEFAULT_HOURS_LOOKBACK})'
    )
    
    parser.add_argument(
        '--no-ai',
        action='store_true',
        help='Skip AI summarization, only show raw data'
    )
    
    parser.add_argument(
        '--config',
        action='store_true',
        help='Display current configuration and exit'
    )
    
    parser.add_argument(
        '--test-github',
        action='store_true',
        help='Test GitHub integration only'
    )
    
    parser.add_argument(
        '--test-calendar',
        action='store_true',
        help='Test Calendar integration only'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Show detailed information during execution'
    )
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Handle --config flag
    if args.config:
        Config.display_config()
        return 0
    
    # Handle test flags
    if args.test_github:
        return test_github_only(args.hours)
    
    if args.test_calendar:
        return test_calendar_only()
    
    # Main workflow
    try:
        # Show configuration if verbose
        if args.verbose:
            Config.display_config()
        
        # Step 1: Fetch GitHub commits
        print_section("📡 Step 1/3: Fetching GitHub Commits")
        github_client = GitHubIntegration()
        repos_data = github_client.get_recent_commits(hours=args.hours)
        
        if args.verbose and repos_data:
            print(github_client.format_commits_summary(repos_data))
        
        # Step 2: Fetch Calendar events
        print_section("📅 Step 2/3: Fetching Calendar Events")
        calendar_client = CalendarIntegration()
        events = calendar_client.get_today_events()
        
        if args.verbose and events:
            print(calendar_client.format_events_summary(events))
        
        # Step 3: Generate summary
        print_section("🤖 Step 3/3: Generating Standup Summary")
        
        summarizer = LLMSummarizer()
        
        if args.no_ai:
            # Use quick summary (no AI)
            summary = summarizer.generate_quick_summary(repos_data, events)
        else:
            # Use AI summarization (pass verbose flag)
            summary = summarizer.generate_standup_summary(repos_data, events, verbose=args.verbose)
        
        # Display final result
        print_section("✨ YOUR STANDUP SUMMARY")
        print(summary)
        print("\n" + "=" * 70)
        
        # Add helpful tip
        print("\n💡 Tip: Copy the summary above for your standup meeting!")
        print(f"⏰ Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user")
        return 130
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if args.verbose:
            import traceback
            print("\nFull traceback:")
            traceback.print_exc()
        return 1


def test_github_only(hours: int) -> int:
    """
    Test GitHub integration only.
    
    Args:
        hours: Number of hours to look back
        
    Returns:
        Exit code (0 for success, 1 for error)
    """
    print_section("🧪 Testing GitHub Integration")
    
    try:
        github_client = GitHubIntegration()
        repos_data = github_client.get_recent_commits(hours=hours)
        
        if repos_data:
            print(github_client.format_commits_summary(repos_data))
            total_commits = sum(data['total_commits'] for data in repos_data.values())
            print(f"✅ Test successful! Found {total_commits} commit(s) across {len(repos_data)} repository(ies)")
        else:
            print("✅ Test successful! No commits found in the specified time period.")
        
        return 0
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return 1


def test_calendar_only() -> int:
    """
    Test Calendar integration only.
    
    Returns:
        Exit code (0 for success, 1 for error)
    """
    print_section("🧪 Testing Calendar Integration")
    
    try:
        calendar_client = CalendarIntegration()
        events = calendar_client.get_today_events()
        
        if events:
            print(calendar_client.format_events_summary(events))
            print(f"✅ Test successful! Found {len(events)} event(s)")
        else:
            print("✅ Test successful! No events found for today.")
        
        return 0
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
