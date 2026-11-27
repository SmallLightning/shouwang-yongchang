// @preview-file on clear
import { Camera2D, Color, Director, DrawNode, Node, Sprite, TextureFilter, Vec2 } from 'Dora';

const sceneTag = 'YC-000A';
const playerPosition = Vec2(36, -12);

const player = Sprite('assets/yc-000a-player.png');
if (!player) {
	error('YC-000A: could not load the player placeholder');
}
player.anchor = Vec2(0.5, 0);
player.position = playerPosition;
player.filter = TextureFilter.Point;
player.scaleX = 3;
player.scaleY = 3;

// Scene coordinates are relative to the test ground center, with +X right and +Y up.
const ground = DrawNode();
ground.drawPolygon([
	Vec2(-168, 0), Vec2(0, -84), Vec2(168, 0), Vec2(0, 84),
], Color(0xff6e9874), 2, Color(0xff375948));
ground.drawEllipse(playerPosition, 19, 7, Color(0xff456c53));

const entry = Director.entry;
if (entry.getChildByTag(sceneTag)) {
	entry.removeChildByTag(sceneTag, true);
}
const scene = Node();
scene.addChild(ground, 0);
scene.addChild(player, 1);
entry.addChild(scene, 0, sceneTag);

const camera = Camera2D(sceneTag);
camera.position = Vec2(0, 0);
camera.zoom = 1;
Director.pushCamera(camera);
scene.onCleanup(() => {
	Director.removeCamera(camera);
	print('[YC-000A] scene cleaned');
});

let sceneCount = 0;
entry.eachChild(child => {
	if (child.tag === sceneTag) {
		sceneCount++;
	}
	return false;
});
print(`[YC-000A] roots=${sceneCount}, children=${scene.children?.count}, camera=${Director.currentCamera.name}`);

