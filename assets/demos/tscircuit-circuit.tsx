export default () => (
  <board width="36mm" height="28mm" layers={2} autorouter="auto_local">
    <pinheader
      name="J1"
      pinCount={2}
      footprint="pinrow2_nopinlabels"
      showSilkscreenPinLabels={false}
      pcbX={-12}
      pcbY={9}
      connections={{ pin1: "net.VCC", pin2: "net.GND" }}
    />

    <chip
      name="U1"
      manufacturerPartNumber="NE555"
      footprint="soic8"
      pinLabels={{
        pin1: "GND",
        pin2: "TRIG",
        pin3: "OUT",
        pin4: "RESET",
        pin5: "CONT",
        pin6: "THRES",
        pin7: "DISCH",
        pin8: "VCC",
      }}
      pinAttributes={{
        VCC: { requiresPower: true },
        GND: { requiresGround: true },
      }}
      schPinArrangement={{
        topSide: { pins: ["VCC", "RESET"], direction: "left-to-right" },
        bottomSide: { pins: ["GND"], direction: "left-to-right" },
        leftSide: { pins: ["DISCH", "THRES", "TRIG"], direction: "top-to-bottom" },
        rightSide: { pins: ["OUT", "CONT"], direction: "top-to-bottom" },
      }}
      connections={{
        GND: "net.GND",
        TRIG: "net.TRIG",
        OUT: "net.OUT",
        RESET: "net.VCC",
        CONT: "net.CONT",
        THRES: "net.TRIG",
        DISCH: "net.DISCH",
        VCC: "net.VCC",
      }}
      pcbX={0}
      pcbY={0}
    />

    <resistor
      name="R1"
      resistance="100k"
      footprint="0603"
      connections={{ pin1: "net.VCC", pin2: "net.DISCH" }}
      pcbX={-10}
      pcbY={-3}
    />

    <resistor
      name="R2"
      resistance="10k"
      footprint="0603"
      connections={{ pin1: "net.DISCH", pin2: "net.TRIG" }}
      pcbX={-10}
      pcbY={-8.5}
    />

    <capacitor
      name="C1"
      capacitance="10uF"
      footprint="0805"
      connections={{ pin1: "net.TRIG", pin2: "net.GND" }}
      pcbX={0}
      pcbY={-8.5}
    />

    <capacitor
      name="C2"
      capacitance="10nF"
      footprint="0603"
      connections={{ pin1: "net.CONT", pin2: "net.GND" }}
      pcbX={7}
      pcbY={7}
    />

    <capacitor
      name="C3"
      capacitance="100nF"
      footprint="0603"
      connections={{ pin1: "net.VCC", pin2: "net.GND" }}
      pcbX={-5}
      pcbY={9.5}
    />

    <resistor
      name="R3"
      resistance="330"
      footprint="0603"
      connections={{ pin1: "net.OUT", pin2: "net.LED_A" }}
      pcbX={9}
      pcbY={0.5}
    />

    <led
      name="D1"
      footprint="0603"
      connections={{ pin1: "net.LED_A", pin2: "net.GND" }}
      pcbX={11.5}
      pcbY={-6}
    />
  </board>
)
