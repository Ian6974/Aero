import discord
from discord.ext import commands

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)


STAFF_ROLE_NAME = "티켓관리자" # 티켓 관리자 역할 이름


class TicketCloseView(discord.ui.LayoutView):
    def __init__(self, value: str, user_mention: str):
        super().__init__(timeout=None)

        close_button = discord.ui.Button(
            label="티켓 닫기",
            style=discord.ButtonStyle.danger,
            custom_id="persistent_ticket_close_button"
        )
        close_button.callback = self.close_callback

        container = discord.ui.Container(
            discord.ui.TextDisplay(content=f"## 🎫 {value} 티켓"),
            discord.ui.TextDisplay(content=f"{user_mention}님 환영합니다.\n관리자가 확인 후 답변드리겠습니다. 문의 내용을 남겨주세요."),
            discord.ui.Separator(),
            discord.ui.ActionRow(close_button)
        )
        self.add_item(container)

    async def close_callback(self, interaction: discord.Interaction):
        await interaction.response.send_message("잠시 후 티켓 채널이 삭제됩니다.", ephemeral=False)
        await interaction.channel.delete(reason="티켓 종료")


class TicketDropdownView(discord.ui.LayoutView):
    def __init__(self):
        super().__init__(timeout=None)

        select_menu = discord.ui.Select(
            placeholder="문의 유형을 선택하세요",
            custom_id="persistent_ticket_dropdown",
            options=[
                discord.SelectOption(label="구매", value="구매", emoji="💳"),
                discord.SelectOption(label="파트너", value="파트너", emoji="🤝"),
                discord.SelectOption(label="문의", value="문의", emoji="📩"),
                discord.SelectOption(label="외주", value="외주", emoji="🛠"),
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

        if value in ["구매", "파트너", "문의", "외주"]: # 원하는 메뉴 추가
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

            await interaction.response.send_message(f"티켓이 생성되었습니다. {channel.mention}", ephemeral=True)

            ticket_view = TicketCloseView(value=value, user_mention=user.mention)
            await channel.send(view=ticket_view)
        else:
            await interaction.response.send_message(f"`{value}` 항목을 선택하셨습니다.", ephemeral=True)


@bot.tree.command(name="티켓")
async def dropdown(interaction: discord.Interaction):
    await interaction.response.send_message("티켓 패널이 생성되었습니다.", ephemeral=True)
    view = TicketDropdownView()
    await interaction.channel.send(view=view)


@bot.event
async def on_ready():
    bot.add_view(TicketDropdownView())
    bot.add_view(TicketCloseView(value="문의", user_mention="@everyone"))

    await bot.tree.sync()
    print(f"login: {bot.user}")
    print(f"https://discord.com/oauth2/authorize?client_id={bot.user.id}&permissions=8&scope=bot")


token = "봇 토큰"
bot.run(token)
