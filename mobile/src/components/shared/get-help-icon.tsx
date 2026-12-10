// ABOUTME: The Get Help icon the lookbook's top bar carries (screens 17, 21 and 23): a heart held between two open
// ABOUTME: hands, filled in one colour, drawn on a 24-point grid.

import Svg, { G, Path } from 'react-native-svg';

const HEART =
  'M12 12.6C9.3 10.4 7.6 8.9 7.6 7 7.6 5.7 8.6 4.6 9.9 4.6c.9 0 1.6.5 2.1 1.2.5-.7 1.2-1.2 2.1-1.2 1.3 0 2.3 1.1 2.3 2.4 0 1.9-1.7 3.4-4.4 5.6z';
const LEFT_HAND =
  'M3.6 11.8c.6 0 1.1.5 1.1 1.1v3.6l2.9 2.6c.3.3.5.7.5 1.1v1.8H4.9v-1.3l-2-1.9c-.3-.3-.5-.8-.5-1.2v-4.7c0-.6.5-1.1 1.2-1.1zM6.3 15.4c.4-.4 1-.4 1.4 0l1.4 1.4c.5.5.8 1.2.8 1.9v3H8.6v-2.2c0-.4-.2-.8-.5-1.1l-1.8-1.6c-.3-.4-.3-1 0-1.4z';

export interface GetHelpIconProps {
  size: number;
  color: string;
}

export function GetHelpIcon({ size, color }: GetHelpIconProps) {
  return (
    // The drawing's ink runs from 4.6 to 21.9; the view box starts 1.25 down so it is centred, level with the icons beside it.
    <Svg width={size} height={size} viewBox="0 1.25 24 24" accessible={false}>
      <G fill={color}>
        {/* The heart sits a little larger and lower than drawn, between the hands' fingertips. */}
        <Path d={HEART} transform="translate(12 9.6) scale(1.2) translate(-12 -8.6)" />
        <Path d={LEFT_HAND} />
        <Path d={LEFT_HAND} transform="matrix(-1 0 0 1 24 0)" />
      </G>
    </Svg>
  );
}
