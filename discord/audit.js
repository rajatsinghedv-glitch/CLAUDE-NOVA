// NXS server report: reads roles, permissions, channels and bot position (read-only, changes nothing)
const { Client, GatewayIntentBits, PermissionFlagsBits: P } = require('discord.js');
const c = new Client({ intents: [GatewayIntentBits.Guilds, GatewayIntentBits.GuildMembers] });
const DANGER = ['Administrator', 'ManageGuild', 'ManageRoles', 'ManageChannels', 'BanMembers', 'KickMembers', 'ManageWebhooks', 'MentionEveryone', 'ModerateMembers'];
c.once('ready', async () => {
  const out = [];
  for (const g of c.guilds.cache.values()) {
    await g.members.fetch().catch(() => {}); await g.roles.fetch(); await g.channels.fetch();
    const me = g.members.me, top = me.roles.highest;
    out.push(`# Server: ${g.name} (id ${g.id})`, `Members: ${g.memberCount} | Owner id: ${g.ownerId} | 2FA for mods: ${g.mfaLevel ? 'ON' : 'OFF'} | Verification level: ${g.verificationLevel}`);
    out.push(`Bot role: "${top.name}" position ${top.position} of ${g.roles.cache.size - 1} | bot is Administrator: ${me.permissions.has(P.Administrator)}`, '');
    out.push('## Roles (high -> low)  [members] dangerous permissions');
    for (const r of [...g.roles.cache.values()].sort((a, b) => b.position - a.position)) {
      const d = DANGER.filter(p => r.permissions.has(P[p]));
      const above = r.position >= top.position && r.id !== top.id ? '  <-- ABOVE BOT' : '';
      out.push(`${r.position}. ${r.name}${r.managed ? ' (bot/integration)' : ''} [${r.members.size}] ${d.join(', ')}${above}`);
    }
    out.push('', '## People with Administrator');
    for (const m of g.members.cache.values()) if (m.permissions.has(P.Administrator)) out.push(`- ${m.user.tag}${m.user.bot ? ' (BOT)' : ''}${m.id === g.ownerId ? ' (OWNER)' : ''} top role: ${m.roles.highest.name}`);
    out.push('', '## Channels');
    const cats = [...g.channels.cache.values()].filter(x => x.type === 4).sort((a, b) => a.position - b.position);
    for (const cat of cats) {
      out.push(`[${cat.name}]`);
      for (const ch of [...g.channels.cache.values()].filter(x => x.parentId === cat.id).sort((a, b) => a.position - b.position)) {
        const ev = ch.permissionOverwrites?.cache.get(g.id); const hidden = ev && ev.deny.has(P.ViewChannel); const ro = ev && ev.deny.has(P.SendMessages);
        out.push(`  - ${ch.name} (type ${ch.type})${hidden ? ' [hidden]' : ''}${ro ? ' [read-only]' : ''}`);
      }
    }
    const wh = await g.fetchWebhooks().catch(() => null); out.push('', `Webhooks: ${wh ? wh.size : 'n/a'}`);
    const bots = g.members.cache.filter(m => m.user.bot); out.push(`Bots in server: ${bots.map(b => b.user.tag).join(', ')}`);
  }
  require('fs').writeFileSync('report.md', out.join('\n')); console.log(out.join('\n')); c.destroy();
});
c.login(process.env.DISCORD_TOKEN).catch(e => { console.error('LOGIN FAILED:', e.message); process.exit(1); });
