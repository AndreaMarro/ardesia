import {AppBridge, PostMessageTransport} from '@modelcontextprotocol/ext-apps/app-bridge';

async function run() {
  const bundle = await (await fetch('/bundle')).json();
  const iframe = document.querySelector('iframe');
  const bridge = new AppBridge(null, {name:'cric-synthetic-host', version:'1.0'}, {openLinks:{}});
  const transport = new PostMessageTransport(iframe.contentWindow, iframe.contentWindow);
  bridge.oninitialized = async () => {
    await bridge.sendToolInput({arguments:{id:'C2-L004'}});
    await bridge.sendToolResult(bundle.result);
  };
  bridge.onopenlink = async ({url}) => {
    if (url !== bundle.allowed) return {isError:true};
    location.assign(url);
    return {};
  };
  await bridge.connect(transport);
  iframe.srcdoc = bundle.resource.text;
}
run().catch(error => { document.querySelector('p').textContent = error.message; console.error(error); });
