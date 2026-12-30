// Three secrets per guest, in the order of Art's cast. The third ones are all about the host nobody has met: the player.
(function (root) {
  const S = [
    ['I was taller this morning.', 'The General proposed to me. I said I would burn for no man.', 'The host blew out every candle in the hall but me.'],
    ['Half of these medals are chocolate.', 'I have never been in a battle. I was in the band.', 'I saluted the host. A chair moved, and I sat in it.'],
    ['I am only here for the fish course.', 'Do not tell Duke Gulper what I said about the fish course.', 'I looked for the host’s name on the list. There is only a blank line.'],
    ['The light is not for show. It is for finding small guests.', 'I sent Captain Bell a bowl of flowers. I meant well.', 'I offered the host a drink. The glass is still full.'],
    ['I have work at dawn. I have never once been on time.', 'Madame Soot howls at me. I pretend to be flattered.', 'I see everything from up there. I have never seen the host’s face.'],
    ['Every rose here was a guest who stayed too long.', 'Bishop Grotte waters me when he thinks I am asleep.', 'Someone lifts me by the shoulders, so gently I forget to scratch.'],
    ['The cathedral thinks I am still on the roof.', 'I have heard nine hundred confessions. Baron Ramshorn’s were dull.', 'I prayed to meet the host. I was moved one seat to the left.'],
    ['The gold in my cracks is worth more than the house.', 'Uncle Moon dropped me the first time. He still sends letters.', 'When the host picks me up, I am not afraid of falling.'],
    ['I have not blinked since 1931.', 'I marked Mr Heron’s poetry. He has not recovered.', 'The host thinks before moving anyone. I approve.'],
    ['The horns do not come off. I have to sleep in the hall.', 'I lost my castle to Mr Marrow. He lost it to a pigeon.', 'I refuse to be moved by anyone. Except, it seems, the host.'],
    ['The crown is mine. The throne is a misunderstanding.', 'Velvet Ruby is the only one I would not bite.', 'I struck at the host’s hand once. It simply waited, then tried again.'],
    ['The suit is empty. Please stop knocking.', 'I am the fish. Do not tell the Duke.', 'From in here the host is very large, and very far above us.'],
    ['I died owing nine people money. Seven are here tonight.', 'Baron Ramshorn cheats. So do I. It has been a lovely friendship.', 'I bet the host would give up. I now owe a tenth person.'],
    ['I only know four songs. I change the hats.', 'I wrote the slow one about the Contessa.', 'I sing to the host every night. I can hear them tapping.'],
    ['I see your future. You will play one more table.', 'My crystal ball is a doorknob.', 'I asked the cards who the host is. They showed me a mirror.'],
    ['I am knitting a scarf. It has eight ends.', 'Aunt is a title. I have no nieces, only witnesses.', 'I counted the hands at this party. There is one too many.']];
  const NEED = [2, 9, 22];   // how many solved tables with this guest before each secret
  root.Secrets = { list: S, NEED, total: S.length * 3 };
})(this);
