import os
import subprocess
import webbrowser

def deploy_to_github():
    """Helper script to deploy to GitHub"""
    
    print("🚀 Cloud Socket Programming - Deployment Helper")
    print("=" * 50)
    
    # Check if git is initialized
    if not os.path.exists('.git'):
        print("📁 Initializing Git repository...")
        subprocess.run(['git', 'init'])
        
    # Add files
    print("📄 Adding files to Git...")
    subprocess.run(['git', 'add', '.'])
    
    # Commit
    commit_message = input("💬 Enter commit message (or press Enter for default): ") or "Initial deployment of Cloud Socket Programming app"
    subprocess.run(['git', 'commit', '-m', commit_message])
    
    # Add remote (user needs to provide)
    remote_url = input("🔗 Enter your GitHub repository URL (https://github.com/username/repo.git): ")
    if remote_url:
        subprocess.run(['git', 'remote', 'add', 'origin', remote_url])
        
        # Push
        print("⬆️ Pushing to GitHub...")
        subprocess.run(['git', 'push', '-u', 'origin', 'main'])
        
        print("✅ Successfully pushed to GitHub!")
        print(f"🌐 Repository: {remote_url}")
        print("📋 Next steps:")
        print("1. Go to https://share.streamlit.io")
        print("2. Connect your GitHub account")
        print("3. Deploy your app")
        print("4. Share the link with others!")
        
        # Open Streamlit Cloud
        if input("🌐 Open Streamlit Cloud now? (y/n): ").lower() == 'y':
            webbrowser.open('https://share.streamlit.io')
    else:
        print("⚠️ Please create a GitHub repository first and run this script again.")

if __name__ == "__main__":
    deploy_to_github()
