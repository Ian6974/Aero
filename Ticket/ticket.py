import discord
from discord.ext import commands
import traceback

intents = discord.Intents.all() # 모든 권한 활성화
bot = commands.Bot(command_prefix="!", intents=intents)


TARGET_ROLE_NAME = "USER"
STAFF_ROLE_NAME = "스태프"  


class AuthView(discord.ui.LayoutView):
    def __init__(self):
        super().__init__(timeout=None)
        
        button = discord.ui.Button(
            label="인증하기",
            style=discord.ButtonStyle.success,
            emoji="✅",
            custom_id="persistent_auth_button" # 고유 ID 필수
        )
        button.callback = self.auth_button_callback

        container = discord.ui.Container(
            discord.ui.TextDisplay(content="# Aero 인증"),
            discord.ui.Separator(),
            discord.ui.TextDisplay(content="아래 버튼을 클릭하여 인증을 하세요."),
            discord.ui.ActionRow(button),
        )
        self.add_item(container)

    async def auth_button_callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        member = interaction.user
        
        role = discord.utils.get(guild.roles, name=TARGET_ROLE_NAME)

        if role is None:
            await interaction.response.send_message(
                f"⚠️ 서버 설정에서 `{TARGET_ROLE_NAME}` 역할을 찾을 수 없습니다!\n서버 설정의 역할 이름이 일치하는지 확인해 주세요.", 
                ephemeral=True
            )
            return

        if role in member.roles:
            await interaction.response.send_message("💡 이미 인증을 완료하여 역할을 가지고 계십니다!", ephemeral=True)
        else:
            try:
                await member.add_roles(role)
                await interaction.response.send_message(f"🎉 인증 완료! 성공적으로 `{TARGET_ROLE_NAME}` 역할이 지급되었습니다.", ephemeral=True)
                print(f"✅ [인증 성공] {member.name} 님에게 '{TARGET_ROLE_NAME}' 역할 지급 완료")
            except discord.Forbidden:
                await interaction.response.send_message("❌ 봇의 권한이 부족합니다. 서버 설정에서 봇 역할을 위로 올려주세요.", ephemeral=True)
            except Exception as e:
                await interaction.response.send_message(f"⚠️ 에러 발생: {e}\n관리자에게 문의해 주세요.", ephemeral=True)
                traceback.print_exc()



class TicketCloseView(discord.ui.LayoutView):
    def __init__(self, value: str, user_mention: str):
       
        super().__init__(timeout=None)
        
        close_button = discord.ui.Button(
            label="티켓 닫기", 
            style=discord.ButtonStyle.danger, 
            emoji="🔒",
            custom_id="persistent_ticket_close_button" # 고유 ID 지정
        )
        close_button.callback = self.close_callback

        container = discord.ui.Container(
            discord.ui.TextDisplay(content=f"## 🎫 {value} 티켓"),
            discord.ui.TextDisplay(content=f"{user_mention}님 환영합니다!\n관리자가 확인 후 답변드리겠습니다. 문의 내용을 남겨주세요."),
            discord.ui.Separator(),
            discord.ui.ActionRow(close_button)
        )
        self.add_item(container)

    async def close_callback(self, interaction: discord.Interaction):
    
        await interaction.response.send_message("🔒 잠시 후 티켓 채널이 삭제됩니다.", ephemeral=False)
        await interaction.channel.delete(reason="티켓 종료")



class TicketDropdownView(discord.ui.LayoutView):
    def __init__(self):
        super().__init__(timeout=None) # 영속성 유지
        
        select_menu = discord.ui.Select(
            placeholder="문의 유형을 선택하세요",
            custom_id="persistent_ticket_dropdown", # 고유 ID 필수
            options=[
                discord.SelectOption(label="구매", value="구매", emoji="💳"),
                discord.SelectOption(label="파트너", value="파트너", emoji="💳"),
                discord.SelectOption(label="문의", value="문의", emoji="💳"),
                discord.SelectOption(label="외주", value="외주", emoji="💳"),
            ],
        )
        select_menu.callback = self.dropdown_callback

        container = discord.ui.Container(
            discord.ui.TextDisplay(content="# Aero 티켓"),
            discord.ui.TextDisplay(content="알맞는 티켓을 열어주세요."),
            discord.ui.Separator(),
            discord.ui.ActionRow(select_menu),
        )
        self.add_item(container)

    async def dropdown_callback(self, interaction: discord.Interaction):
        value = interaction.data.get("values")[0]
        
        if value in ["구매", "파트너", "문의", "외주"]:
            guild = interaction.guild
            user = interaction.user

            staff_role = discord.utils.get(guild.roles, name=STAFF_ROLE_NAME)

          
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(read_messages=False),
                user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
                guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
            }

       
            if staff_role is not None:
                overwrites[staff_role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)

     
            channel = await guild.create_text_channel(
                name=f"티켓-{user.name}",
                overwrites=overwrites,
                topic=f"{user.name}님의 {value} Ticket"
            )

            await interaction.response.send_message(f"✅ 티켓이 생성되었습니다! {channel.mention}", ephemeral=True)

            ticket_view = TicketCloseView(value=value, user_mention=user.mention)
            await channel.send(view=ticket_view)
        else:
            await interaction.response.send_message(f"✅ `{value}` 항목을 선택하셨습니다.", ephemeral=True)


@bot.tree.command(name="티켓")
async def dropdown(interaction: discord.Interaction):
    await interaction.response.send_message("✅ 티켓 메뉴 UI가 생성되었습니다!", ephemeral=True)
    view = TicketDropdownView()
    await interaction.channel.send(view=view)


# --- [명령어 2] /버튼 (인증 패널) ---
@bot.tree.command(name="인증")
async def button_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("✅ 인증 UI가 생성되었습니다!", ephemeral=True)
    view = AuthView()
    await interaction.channel.send(view=view)


# --- [명령어 3] /웹버튼 ---
@bot.tree.command(name="테스트")
async def link_button(interaction: discord.Interaction):
    await interaction.response.send_message("✅ 웹버튼 UI가 생성되었습니다!", ephemeral=True)

    container = discord.ui.Container(
        discord.ui.TextDisplay(content="테스트"),
        discord.ui.Separator(),
        discord.ui.ActionRow(
            discord.ui.Button(
                label="테스트",
                style=discord.ButtonStyle.link,
                url="https://youtube.com"
            )
        ),
    )
    view = discord.ui.LayoutView()
    view.add_item(container)
    await interaction.channel.send(view=view)


@bot.event
async def on_ready():
    bot.add_view(AuthView())
    bot.add_view(TicketDropdownView())

    bot.add_view(TicketCloseView(value="문의", user_mention="@everyone"))
    
    await bot.tree.sync()
    print(f"login: {bot.user}")
    print(f"https://discord.com/oauth2/authorize?client_id={bot.user.id}&permissions=8&scope=bot")


봇토큰 = "토큰 쓰세요"
bot.run(봇토큰)