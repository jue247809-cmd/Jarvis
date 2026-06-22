import os
import sys
import time
import webbrowser
from openai import OpenAI

# 1. 경로 설정 및 파일 확인
script_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(script_dir, '.env')

api_key = None

# 2. .env 파일 강제 분석 시스템 (공백, 유령 글자(BOM), 따옴표 완벽 제거)
if os.path.exists(env_path):
    try:
        # utf-8-sig는 윈도우 특유의 유령 글자(BOM)를 자동으로 지워줍니다.
        with open(env_path, 'r', encoding='utf-8-sig') as f:
            for line in f:
                line = line.strip()
                # 빈 줄이거나 주석이면 패스
                if not line or line.startswith('#'):
                    continue
                
                if '=' in line:
                    key, value = line.split('=', 1)
                    # 앞뒤 공백을 강제로 완전히 지워버립니다.
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    
                    # 어떤 형태로 적었든 OPENAI_API_KEY만 발견되면 강제로 주입
                    if "OPENAI_API_KEY" in key:
                        api_key = value
                        os.environ["OPENAI_API_KEY"] = value
                        break
    except Exception as e:
        print(f"⚠️ .env 파일을 읽는 중 시스템 오류 발생: {e}")

# 3. 최종 API 키 검사 및 친절한 진단 메세지
if not api_key:
    print("\n❌ 에러: .env 파일 내부에서 올바른 API 키 형식을 읽지 못했습니다.")
    print(f"📍 현재 확인된 .env 파일 경로: {env_path}")
    print("\n💡 [해결책] VS Code에서 .env 파일을 열고 내부가 아래처럼 되어있는지 '꼭' 확인하세요:")
    print("--------------------------------------------------")
    print("OPENAI_API_KEY=sk-proj-OPENAI_API_KEY=sk-proj-IAnXTVbFy7cdT3BlbkFJKVIV5H3JYMjD6bcpE0Pt2JYGhw9w6u9FqeTeZhCy7LjzPfoyD3Qy_x0_qehoo_PcjW8al7shcA")
    print("--------------------------------------------------")
    print("⚠️ 주의: 등호(=) 앞뒤로 절대로 띄어쓰기를 하지 마세요!")
    sys.exit()

# OpenAI 클라이언트 초기화
client = OpenAI(api_key=api_key)

def speak(text):
    """라이브러리 충돌 없이 윈도우 시스템 명령어로 안전하게 목소리를 출력하는 함수"""
    filename = "jarvis_voice.mp3"
    abs_path = os.path.join(script_dir, filename)
    
    try:
        if os.path.exists(abs_path):
            try:
                os.remove(abs_path)
            except PermissionError:
                filename = f"jarvis_voice_{int(time.time())}.mp3"
                abs_path = os.path.join(script_dir, filename)

        response = client.audio.speech.create(
            model="tts-1",
            voice="onyx", 
            input=text
        )
        response.stream_to_file(abs_path)
        
        powershell_cmd = f'(New-Object Media.Player).Play("{abs_path}"); Start-Sleep -s 6'
        os.system(f'start /min powershell -Command "{powershell_cmd}"')

    except Exception as e:
        print(f"\n🔊 [오디오 출력 에러]: {e}")

def ask_jarvis(user_message):
    """OpenAI API를 통해 자비스의 답변을 생성하는 함수"""
    try:
        system_instruction = (
            "너는 영화 아이언맨에 나오는 인공지능 비서 '자비스(JARVIS)'야. "
            "사용자를 '주인님'이라고 부르며, 항상 정중하면서도 "
            "약간의 위트와 유머를 섞어서 대답해줘. 음성으로 읽어주는 답변이므로 2줄 이내로 짧고 깔끔하게 말해줘."
        )

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_message}
            ],
            max_tokens=150,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"연결 중에 오류가 발생했습니다: {e}"

def execute_command(user_input):
    """사용자의 입력 중에서 컴퓨터 제어 명령을 감지해 실행"""
    if "유튜브" in user_input and ("켜" in user_input or "열" in user_input):
        msg = "유튜브를 브라우저에서 실행합니다, 주인님."
        print(f"🤖 자비스: {msg}")
        speak(msg)
        webbrowser.open("https://www.youtube.com")
        return True
        
    elif "메모장" in user_input and ("켜" in user_input or "열" in user_input):
        msg = "메모장을 실행합니다, 주인님."
        print(f"🤖 자비스: {msg}")
        speak(msg)
        os.system("notepad.exe")
        return True
        
    elif "검색해줘" in user_input:
        search_query = user_input.replace("검색해줘", "").strip()
        msg = f"구글에서 {search_query}(을)를 검색합니다, 주인님."
        print(f"🤖 자비스: {msg}")
        speak(msg)
        webbrowser.open(f"https://www.google.com/search?q={search_query}")
        return True

    return False

# --- 프로그램 가동 ---
if __name__ == "__main__":
    start_welcome = "시스템 가동 완료. 말씀하십시오, 주인님."
    print(f"🤖 자비스: {start_welcome}")
    speak(start_welcome)

    while True:
        try:
            user_input = input("\n😎 당신: ")
            
            if not user_input.strip():
                continue
                
            if user_input.lower() in ['종료', 'exit', 'quit', '꺼라']:
                goodbye_text = "시스템을 안정화하고 전원을 종료합니다. 좋은 하루 보내십시오, 주인님."
                print(f"\n🤖 자비스: {goodbye_text}")
                speak(goodbye_text)
                time.sleep(2)
                break
            
            is_system_command = execute_command(user_input)
            
            if not is_system_command:
                reply = ask_jarvis(user_input)
                print(f"\n🤖 자비스: {reply}")
                speak(reply)
                
        except KeyboardInterrupt:
            print("\n🤖 자비스: 프로그램이 강제 종료되었습니다.")
            break