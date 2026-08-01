import discord
from discord.ext import commands

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)


TARGET_ROLE_NAME = "USER" # 인증 하면 줄 역할 이름


class AuthView(discord.ui.LayoutView):
    def __init__(self):
        super().__init__(timeout=None)

        button = discord.ui.Button(
            label="인증하기",
            style=discord.ButtonStyle.success,
            emoji="✅",
            custom_id="persistent_auth_button"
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
                f"서버 설정에서 `{TARGET_ROLE_NAME}` 역할을 찾을 수 없습니다!\n서버 설정의 역할 이름이 일치하는지 확인해 주세요.",
                ephemeral=True
            )
            return

        if role in member.roles:
            await interaction.response.send_message("이미 인증을 완료하여 역할을 가지고 계십니다!", ephemeral=True)
        else:
            try:
                await member.add_roles(role)
                await interaction.response.send_message(f"인증이 완료되어 **{TARGET_ROLE_NAME}** 역할을 지급합니다.", ephemeral=True)
            except discord.Forbidden:
                await interaction.response.send_message("봇의 권한이 부족합니다. 서버 설정에서 봇 역할을 위로 올려주세요.", ephemeral=True)
            except Exception as e:
                await interaction.response.send_message(f"오류 발생: {e}\n관리자에게 문의해 주세요.", ephemeral=True)


@bot.tree.command(name="인증")
async def button_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("인증 패널을 전송하였습니다.", ephemeral=True)
    view = AuthView()
    await interaction.channel.send(view=view)


@bot.event
async def on_ready():
    bot.add_view(AuthView())

    await bot.tree.sync()
    print(f"login: {bot.user}")
    print(f"https://discord.com/oauth2/authorize?client_id={bot.user.id}&permissions=8&scope=bot")


token = "토큰 쓰세요"
bot.run(token)
