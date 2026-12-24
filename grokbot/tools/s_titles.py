from mkscene import mk
t=lambda s,x,y,z,ls,c='#000',e='':f'      <text x="{x}" y="{y}" font-family="Bot Sans" font-size="{z}" letter-spacing="{ls}" fill="{c}"{e}>{s}</text>'
B='#1084fe'
mk('call-words',269,300,'\n'.join([t('n',-333.70,655.05,419.9,1.35,B,' data-on="269-272" data-cam="hey"'),t('you join the call',2.4,655.05,419.9,1.35,B,' data-on="269-283" data-cam="hey"'),t('join the call at',-109.2,655.1,419.9,1.45,B,' data-on="284-288" data-cam="hey2"'),t('the call at',-95.7,655.1,419.9,1.25,B,' data-on="289-300" data-cam="hey3"')]),'#e9f3fd')
mk('learns',581,629,t('Learns and makes recommendations',236.5,566.4,90.4,-.23,e=' data-cam="learns"'))
mk('works',995,1036,t('Works with other bots',529.4,566.35,90.1,.08,e=' data-cam="works"'))
mk('knows',1516,1536,t('Knows your business',547.3,566.5,90.6,-.13,e=' data-cam="knows"'))
mk('say-hi',2084,2178,'      <g data-cam="sayhi">'+t('Say hi to<tspan data-on="2123-2178" letter-spacing="-.2"> your</tspan><tspan data-on="2127-2178" letter-spacing="-.25"> new</tspan><tspan data-on="2131-2178" letter-spacing="-.2"> teammates</tspan>',786.7,566.6,90.3,-.03)+'</g>')
