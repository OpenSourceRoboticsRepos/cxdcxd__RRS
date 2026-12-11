import glob, os, numpy as np, onnx, onnxruntime as ort
ok = 0; files = sorted(glob.glob('/models/*.onnx'))
for f in files:
    m = onnx.load(f)
    consts = {n.name: onnx.numpy_helper.to_array(n).tolist() for n in m.graph.initializer if n.name in ('version_number','memory_size','continuous_action_output_shape','action_output_shape','is_continuous_control')}
    s = ort.InferenceSession(f, providers=['CPUExecutionProvider'])
    feeds = {}
    for i in s.get_inputs():
        shp = [1 if (d is None or isinstance(d, str)) else d for d in i.shape]
        feeds[i.name] = np.random.RandomState(0).uniform(-1, 1, shp).astype(np.float32)
    outs = s.run(None, feeds)
    nparams = sum(int(np.prod(t.dims)) for t in m.graph.initializer)
    print(f"{os.path.basename(f)}: inputs={[(i.name,i.shape) for i in s.get_inputs()]} params={nparams} consts={consts}")
    for o, v in zip(s.get_outputs(), outs):
        print(f"   out {o.name} shape={np.shape(v)} sample={np.ravel(v)[:4].round(3).tolist()}")
    ok += 1
print(f"[onnx] RESULT: {ok}/{len(files)} PourNet policies loaded and ran a forward pass")
