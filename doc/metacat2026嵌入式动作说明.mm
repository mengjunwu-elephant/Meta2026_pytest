
<map>
  <node ID="root" TEXT="metacat2026嵌入式动作说明">
    <node TEXT="Active Mode" ID="479e87b566407459f32b228585a90f8a" STYLE="bubble" POSITION="right">
      <node TEXT="短触摸" ID="5790aae9963fe2d95328531bafdfa519" STYLE="fork">
        <node TEXT="独立触摸" ID="40374634f2456ffe4cec70118ec252e9" STYLE="fork">
          <node TEXT="触摸头前/头后   随机9选1" ID="7c8cff0aa32c9775f30201a6ac9ba3c5" STYLE="fork">
            <node TEXT="" ID="0e806c4d9144ad74fc2ca8c2b809e923" STYLE="fork">
              <node TEXT="动作1的随机动作和Awake Mode的随机动作一致" ID="a42ae6badd54669e65e9c6064cff1862" STYLE="fork"/>
            </node>
            <node TEXT="动作6" ID="879400367dd7beb06996fb32847fbeb5" STYLE="fork">
              <node TEXT="AI动作13" ID="10d053e403d7bc17309024e42d02c014" STYLE="fork"/>
            </node>
          </node>
          <node TEXT="触摸下巴→" ID="82219c5b267db20c1f7b2355ffa63932" STYLE="fork">
            <node TEXT="" ID="644977aed5f90a77bab0dc255acbcfa8" STYLE="fork"/>
          </node>
          <node TEXT="触摸背部→触摸背前/背左/背右  随机8选1" ID="2a5b781cd1425104b641ebd8cc818884" STYLE="fork">
            <node TEXT="" ID="c83826f2a2b04f401e4092f1adb0aa4e" STYLE="fork"/>
            <node TEXT="AI动作6.7" ID="909ca81de2d113f84cf70ede5979607a" STYLE="fork"/>
          </node>
        </node>
        <node TEXT="组合触摸" ID="270d2298c282d34b7592e9c5bc0a0db3" STYLE="fork">
          <node TEXT="头前→头后" ID="30bb221488c58aef43d10fab11fff418" STYLE="fork">
            <node TEXT="抬头  	音频0004  	eye_shake " ID="032d0318e28f79c030ed53d85751d07c" STYLE="fork"/>
            <node TEXT="抬头+向左/右  	音频0007  	 " ID="932616e68e8db5a9631eef2af122dbd1" STYLE="fork"/>
            <node TEXT="左右转头*2【先左/先右】  	  	 " ID="d1aef9058e97afb37ec7b01b84ca9d36" STYLE="fork"/>
          </node>
          <node TEXT="头前→头后" ID="4599400da765504b3ef43de455e1fdd5" STYLE="fork">
            <node TEXT="完成动作后，开始播放声音和眼睛，直到连续结束  	音频0002  	eye_sleepy_close " ID="2230efdb2d8391e55a980978a20ee283" STYLE="fork"/>
          </node>
          <node TEXT="头后→头前" ID="e46e9a8da0950e52844b817ddeaafab2" STYLE="fork">
            <node TEXT="左右转头*2【先左/先右】  	声音0007 " ID="d2523808f5fb8f573bc58ead1661cc1c" STYLE="fork"/>
            <node TEXT="低头+左右转头+摇尾巴*1/2/3  	声音0007 " ID="ac0f787e1d8afdc093ac74a37b56fb22" STYLE="fork"/>
          </node>
          <node TEXT="背左→背前" ID="3972d2b428031c20ad34c48e763ff680" STYLE="fork">
            <node TEXT="向左，同时低头  	声音0001  	eye_small " ID="e352671dccc2a0340f8b25a6978ec1c2" STYLE="fork"/>
            <node TEXT="抬头的同时左摇头*1/2  ，摇尾巴*2/3	  	 " ID="c211c44abe80d07aef77b80aca14f939" STYLE="fork"/>
          </node>
          <node TEXT="背右→背前" ID="36dc1fd24993cf33a72786a528b59a44" STYLE="fork">
            <node TEXT="向右，同时完成一次点头  	声音0001  	eye_shake " ID="a201a4af484ebae1046ec5243d5209de" STYLE="fork"/>
            <node TEXT="抬头的同时右摇头*1/2 +摇尾巴2/3 	  	 " ID="89c98061aef3dd418887a741a98c00e8" STYLE="fork"/>
          </node>
          <node TEXT="同时触摸下巴+背→" ID="e375452aa0bde2c622db931fd70f1685" STYLE="fork">
            <node TEXT="动作1——做转头，再低头抬头2次+喵叫声+眨眼" ID="6ab9bf20ce3717bbddac4a5d15b176bf" STYLE="fork"/>
            <node TEXT="动作2——头部微微向左（右）+心跳声+尾巴2/3次+眨眼" ID="7a5ede2fb375456e3f465a963e2783dd" STYLE="fork"/>
            <node TEXT="动作3——头部逆时针旋转+呼噜声+尾巴左右1次+眯眼" ID="58b505184a53b45ea400d1c3de46657b" STYLE="fork"/>
          </node>
          <node TEXT="背前→背左/背右" ID="220a24a2f254e0848d4b861cc52b2c10" STYLE="fork">
            <node TEXT="完成动作后，开始播放声音和眼睛，直到连续结束  	声音0008  	eye_sleepy_close  " ID="7bcfd84d9e4f9812982ef60b983fa6d8" STYLE="fork"/>
          </node>
          <node TEXT="同时触摸头+背" ID="95675fd83fafc9b0b9aec69053ada0a5" STYLE="fork">
            <node TEXT="" ID="c33b7471621f8af9a9a49b5e7458b64d" STYLE="fork"/>
          </node>
          <node TEXT="背前+背左+背右/背左+背右" ID="01105edc2e11fbd7b8b2591c27fa5f82" STYLE="fork">
            <node TEXT="" ID="55721af957fbe503b0aca7c92af06644" STYLE="fork"/>
          </node>
        </node>
      </node>
      <node TEXT="长触摸" ID="d81cc983df542d8c724e4eb34e55d0e4" STYLE="fork">
        <node TEXT="" ID="ecb19e02077b811b7cdf55129fe14ac9" STYLE="fork"/>
        <node TEXT="触摸头部" ID="b12bcc888fe0e8de50c8baf9312c0499" STYLE="fork">
          <node TEXT="" ID="9dcc38178b48c2c2e622fafdae2b19f5" STYLE="fork">
            <node TEXT="完成动作后，播放呼噜声直到触摸结束" ID="251cc3c69e663785d2edeea1fa834dab" STYLE="fork"/>
          </node>
          <node TEXT="AI动作10.3.4.5" ID="1313076f217f004733b3cffa56032f95" STYLE="fork">
            <node TEXT="完成动作后，播放呼噜声直到触摸结束" ID="ae66a667c7179c48ecf0e6ba40b1cdde" STYLE="fork"/>
          </node>
        </node>
        <node TEXT="触摸下巴→" ID="551a205637523c91ee97fe2826c50f21" STYLE="fork">
          <node TEXT="" ID="4c34d7088d990eda91d5aa4ec25d36ff" STYLE="fork"/>
        </node>
        <node TEXT="触摸背部" ID="8b9754c7e3e4fa279cdf8538c8d53efe" STYLE="fork">
          <node TEXT="" ID="8c0780333f00e3e3472ce465be45bdb2" STYLE="fork">
            <node TEXT="完成动作后，播放心跳声直到触摸结束" ID="96bbec96ff231633bc01218b435c4352" STYLE="fork"/>
          </node>
        </node>
      </node>
    </node>
    <node TEXT="Awake Mode" ID="ac5d4000a610486c035081bf206ce425" STYLE="bubble" POSITION="right">
      <node TEXT="1/2概率30~60S叫一声" ID="81215a7723804ec757089fd7e2099a7e" STYLE="fork"/>
      <node TEXT="10~16S头部运动一次" ID="bf7f30b5375eca521439546d26f66cb6" STYLE="fork">
        <node TEXT="头部运动随机8选1为：8个动作（按动作1~动作8为：上、下、左、右、左上、左下、右上、右下）随机选择---运动的角度随机（10度+随机度数）---运动速度随机" ID="2f5aabb421123c450dc4e9aaeb51ed69" STYLE="fork"/>
      </node>
      <node TEXT="1/2概率尾巴动1~3次" ID="a94a3cde2f996a3e7a48a704e82334eb" STYLE="fork">
        <node TEXT="尾巴随机运动：运动的角度随机---运动速度随机" ID="b129e0143f75fb6d3cac24b2f78a9ef4" STYLE="fork"/>
      </node>
    </node>
    <node TEXT="Sleepy Mode" ID="8ce15ff4c5162f578358d54a2d2d6c00" STYLE="bubble" POSITION="right">
      <node TEXT="" ID="b71d7b07cd2a992e9ddc1d503b6d374b" STYLE="fork"/>
    </node>
    <node TEXT="Sleep Mode" ID="69f21d9ac30f06400f76c042d009f16b" STYLE="bubble" POSITION="right">
      <node TEXT="" ID="8d3cc371d0dce41b2c14796268ca346c" STYLE="fork"/>
    </node>
    <node TEXT="满电模式" ID="afa68a8aaf9cd4ea418131f578d0d0be" STYLE="bubble" POSITION="right">
      <node TEXT="电池电压到8.16V判断为满电模式" ID="c2ac6b6515de47168b44fc3a8a11c5b6" STYLE="fork"/>
    </node>
    <node TEXT="低电量模式" ID="90f433e492dffa5fc7614ac80315a78a" STYLE="bubble" POSITION="right">
      <node TEXT="电池电压低于6.4V时触发低电量提醒，低头并且眼睛显示紫色闪灯电池图片，始终保持，触摸或者检测到语音以后退出，如果开机检测到低电量同样会进入此模式，通过触摸或者语音可以退出该模式，退出该模式后，每隔十分钟会重新检测电池电压" ID="0a7520f7ce9cefe25d3ae82bd8f0b929" STYLE="fork"/>
    </node>
    <node TEXT="断电模式" ID="5e9be27703acd3124df10c8b894b0b2d" STYLE="bubble" POSITION="right">
      <node TEXT="电池电压达到5.8V自动断电关机" ID="8356546761b73af61248c08c26a915ca" STYLE="fork"/>
    </node>
    <node TEXT="静音模式" ID="f50dd7c5bf4c6da94a96d9db0997c321" STYLE="bubble" POSITION="right">
      <node TEXT="静音" ID="991c72c265e05697502d9d2e4e6200ac" STYLE="fork">
        <node TEXT="	眼睛静音符号 " ID="911c36468b4de728835563923cd0e6cf" STYLE="fork"/>
      </node>
      <node TEXT="响铃" ID="d0800bc5e2a54415d0fb3790aad9b537" STYLE="fork">
        <node TEXT="0007  	眼睛响铃符号 " ID="2f6c20c0d7d561278dd876ec6e5a8998" STYLE="fork"/>
      </node>
    </node>
    <node TEXT="陀螺仪模式" ID="0300b9dbb0dd271dab0c62314f736a53" STYLE="bubble" POSITION="right">
      <node TEXT="AI动作8，声音0007" ID="0f8eab86707ebe6a24375e9f2a6d9e46" STYLE="fork"/>
      <node TEXT="AI动作9，声音0008" ID="d02f69e46095f85445fa225de406d659" STYLE="fork"/>
    </node>
    <node TEXT="nfc模式" ID="6e5160951d0ca1c3367a7c7f2493c9d6" STYLE="bubble" POSITION="right">
      <node TEXT="【鱼】抬头，左右轻晃   音频0004 " ID="7ada9d7c2ad8ad1eea439ed154e83dbc" STYLE="fork"/>
      <node TEXT="【猫罐头】低头，左右轻晃，抬头，音频 0007" ID="55356695a358207e3a277e636f461d09" STYLE="fork"/>
      <node TEXT="【猫条】低头抬头*2/3/4  喵两声" ID="f2f287d28eb293e39d93ca293e5340d4" STYLE="fork"/>
    </node>
  </node>
</map>