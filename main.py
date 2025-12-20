"""Enhanced CLI interface for healthcare agent with multi-step workflows."""

import sys
from agent.orchestrator import HealthcareAgent
from utils.logger import get_logger


def print_welcome():
    """Print welcome message."""
    print("\n" + "="*80)
    print("  HEALTHCARE WORKFLOW AGENT v2.0")
    print("  Powered by LangChain + HuggingFace + Multi-Step Workflows")
    print("="*80)
    print("\n🏥 This agent coordinates healthcare workflows (no medical advice).")
    print("\n📋 Available functions:")
    print("  • search_patient - Find patients by name")
    print("  • get_patient_info - Get patient details")
    print("  • get_lab_results - Retrieve lab results")
    print("  • schedule_appointment - Book appointments (dry-run by default)")
    print("  • check_insurance - Verify coverage")
    print("\n✨ New features:")
    print("  • Multi-step workflows (automatic patient search + scheduling)")
    print("  • Conversation context (remembers recent patients)")
    print("  • Safety filtering (blocks medical advice requests)")
    print("  • Dry-run confirmations (preview before executing)")
    print("\n💡 Example requests:")
    print("  'Find patient John Smith'")
    print("  'Show me lab results for patient 12345678'")
    print("  'Schedule Jane Doe for cardiology on 2025-12-25 14:00'")
    print("  'Check insurance for patient 12345678'")
    print("  'Get info on patient 23456789'")
    print("\n⚠️  What I CANNOT do:")
    print("  • Provide medical advice or interpretations")
    print("  • Make diagnoses")
    print("  • Recommend treatments")
    print("\n🔧 Commands:")
    print("  • 'help' - Show this message again")
    print("  • 'context' - View conversation context")
    print("  • 'reset' - Clear conversation history")
    print("  • 'exit' or 'quit' - End session")
    print("="*80 + "\n")


def print_help():
    """Print help message."""
    print("\n" + "="*80)
    print("  HELP - HEALTHCARE WORKFLOW AGENT")
    print("="*80)
    print("\n📖 How to use:")
    print("\n1. SIMPLE QUERIES:")
    print("   'Find patient John Smith'")
    print("   'Get labs for patient 12345678'")
    print("\n2. MULTI-STEP WORKFLOWS:")
    print("   'Schedule Jane Doe for cardiology tomorrow at 2pm'")
    print("   → Agent will: search patient → check insurance → schedule appointment")
    print("\n3. FOLLOW-UP QUESTIONS:")
    print("   After getting a patient, you can say:")
    print("   'What about their insurance?'")
    print("   'Schedule them for cardiology'")
    print("\n4. DRY-RUN CONFIRMATIONS:")
    print("   Appointments default to 'dry-run' (preview only)")
    print("   Review the preview, then type 'confirm' to actually schedule")
    print("\n5. SAFETY FEATURES:")
    print("   ❌ 'What does high glucose mean?' → Blocked (medical advice)")
    print("   ✅ 'Show glucose results' → Allowed (retrieve data)")
    print("\n6. DATE FORMATS:")
    print("   Use ISO format: 2025-12-25 14:00")
    print("   Or natural: 'tomorrow at 2pm' (agent will interpret)")
    print("="*80 + "\n")


def main():
    """Run the enhanced CLI interface."""
    logger = get_logger()
    logger.log_session_start()
    
    print_welcome()
    
    try:
        # Initialize agent
        print("🔄 Initializing agent with HuggingFace model...")
        agent = HealthcareAgent()
        print("✅ Agent ready!\n")
        
        # Main loop
        while True:
            try:
                # Get user input
                user_input = input("\n👤 You: ").strip()
                
                # Check for exit
                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("\n👋 Goodbye! Check audit.log for session details.")
                    break
                
                # Skip empty input
                if not user_input:
                    continue
                
                # Handle special commands
                if user_input.lower() == 'help':
                    print_help()
                    continue
                
                if user_input.lower() == 'context':
                    print("\n" + agent.get_context_summary())
                    continue
                
                if user_input.lower() == 'reset':
                    agent.reset()
                    print("\n✅ Conversation context cleared.")
                    continue
                
                # Process request
                print("\n🤖 Agent: [Processing...]\n")
                response = agent.process_request(user_input)
                print(f"🤖 Agent:\n{response}\n")
                
            except KeyboardInterrupt:
                print("\n\n⚠️  Session interrupted by user.")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}")
                logger.log_error(str(e))
                print("💡 Tip: Type 'help' for usage examples")
                continue
    
    except Exception as e:
        print(f"\n❌ Failed to initialize agent: {str(e)}")
        print("\n🔧 Troubleshooting:")
        print("1. Check your HuggingFace token in .env (optional but recommended)")
        print("2. Ensure you have internet connection")
        print("3. Try a different model in config.py")
        print("4. Check that all dependencies are installed:")
        print("   pip install langchain langchain-huggingface faker python-dotenv")
        logger.log_error(f"Initialization failed: {str(e)}")
        return 1
    
    finally:
        logger.log_session_end()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())