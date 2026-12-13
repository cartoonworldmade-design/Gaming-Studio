local started=false
minetest.register_on_joinplayer(function(player)
 if started then return end
 started=true
 local name=player:get_player_name()
 minetest.emerge_area({x=-24,y=-5,z=-24},{x=24,y=15,z=24},function(_,_,remaining)
 if remaining~=0 then return end
 local p=minetest.get_player_by_name(name)
 if not p then return end
 local y=8
 for x=-16,16 do for z=-16,16 do
 minetest.set_node({x=x,y=y-1,z=z},{name='default:stonebrick'})
 for h=y,y+4 do minetest.set_node({x=x,y=h,z=z},{name='air'}) end
 end end
 minetest.set_timeofday(0.45)
 local t=0
 local function step()
 local q=minetest.get_player_by_name(name)
 if not q then return end
 t=t+1
 local a=t*0.015
 q:set_pos({x=12*math.cos(a),y=y+0.1,z=12*math.sin(a)})
 q:set_look_horizontal(math.atan2(math.cos(a),-math.sin(a)))
 if t%12==0 and t<=360 then
 local i=math.floor(t/12)-1
 minetest.set_node({x=(i%6)-3,y=y+math.floor(i/6),z=0},{name='default:wood'})
 end
 minetest.after(0.15,step)
 end
 step()
 end)
end)
